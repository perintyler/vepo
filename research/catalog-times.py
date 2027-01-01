"""Index research file timestamps and direct benchmark clocks without editing the evidence."""
import collections, datetime as dt, hashlib, json, os, re, tempfile
from pathlib import Path
root = Path(__file__).resolve().parent
skip={"timeline.jsonl","events.jsonl","TEST-LOG.md","record.py","catalog-times.py"}
def stamp(t):
    return dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def iso(v):
    if not isinstance(v,str) or not re.match(r'^20\d\d-\d\d-\d\d[T ]',v):return None
    try:
        d=dt.datetime.fromisoformat(v.replace('Z','+00:00'))
    except ValueError:return None
    if d.tzinfo is None:return None
    return d.astimezone(dt.timezone.utc).isoformat().replace('+00:00','Z')
def recorded(obj):
    if isinstance(obj,list):
        for x in obj:yield from recorded(x)
    if isinstance(obj,dict):
        for key,value in obj.items():
            if key in ('start','end','start_time','end_time','started_at','completed_at','started_utc','finished_utc','checked_utc','timestamp','time','generated_at','created_at','run_at','observed_utc','reported_utc','artifact_write_utc'):
                t=iso(value)
                if t:yield t
            if isinstance(value,(dict,list)):yield from recorded(value)
def timestamps(data,ext):
    if ext not in ('.json','.jsonl','.ndjson'):return []
    times=set()
    for line in ([data] if ext=='.json' else data.splitlines()):
        try:times.update(recorded(json.loads(line)))
        except (ValueError,UnicodeError,RecursionError):continue
    return sorted(times)
paths=sorted(p for p in root.rglob('*') if p.is_file() and not p.is_symlink() and p.relative_to(root).as_posix() not in skip and not any(x in ('.git','__pycache__','.DS_Store') for x in p.parts))
counter=collections.Counter()
with tempfile.NamedTemporaryFile(mode='w',dir=root,suffix='.tmp',delete=False) as out:
    for p in paths:
        raw=p.read_bytes()
        times=timestamps(raw,p.suffix)
        rec=dict(path=p.relative_to(root).as_posix(),last_write_utc=stamp(p.stat().st_mtime),sha256=hashlib.sha256(raw).hexdigest())
        if times:
            rec.update(first_embedded_utc=times[0],last_embedded_utc=times[-1],distinct_timestamps=len(times))
            counter['with_embedded_times']+=1
        if p.suffix=='.md':
            title=re.search(r'^# (.+)$',raw.decode('utf-8','replace'),re.M)
            if title:rec['title']=title.group(1)[:180]
        counter['artifacts']+=1
        out.write(json.dumps(rec,ensure_ascii=False)+'\n')
os.replace(out.name,root/'timeline.jsonl')
print(dict(counter))
