"""Export just the anonymized durations and capture mode from the reconstructed window."""
from pathlib import Path
import json, math, datetime as dt
directory = Path(__file__).parent
report = json.loads((directory/'report.json').read_text())
def parse(t):
    return dt.datetime.fromisoformat(t.replace('Z','+00:00'))
start, end = map(parse, report['window'])
rows=[]
with (Path.home()/'.local/share/vepo/events/2026-12-15.jsonl').open() as data:
    for line in data:
        e=json.loads(line)
        if e.get('kind')!='run' or e.get('leased') or e['warmth']!='warm' or not start<=parse(e['time'])<end or e['build']['sha'][:7] not in report['by_build']:
            continue
        rows.append([max(e['total_us']-e['exec_us'],0),e['mount_us'],int(e['capture'])])
rows.sort()
for group,mode in [('warm',None),('capture_off',0),('capture_on',1)]:
    records=[r for r in rows if mode is None or r[2]==mode]
    assert len(records)==report[group]['n']
    for key,i in [('mount',1),('overhead',0),('remainder',2)]:
        values=sorted(r[i] if i<2 else r[0]-r[1] for r in records)
        assert min(values)>=0
        assert [round(values[math.ceil(len(values)*n/100)-1]/1e6,4) for n in [50,95]]+[round(sum(values)/1e6,3)]==report[group][key]
print('All counts, percentiles and totals match.',len(rows),'records. Max overhead in microseconds',rows[-1][0])
(directory/'durations.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
