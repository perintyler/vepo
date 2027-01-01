"""Metadata-only role bindings. Never read conversation text."""
import subprocess, sys, datetime, fcntl, json, os, sqlite3, tempfile, uuid
from pathlib import Path

def write(path, data):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2)
    os.replace(f.name, path)

def read(path):
    return json.loads(path.read_text()) if path.exists() else {}

def validate(root,role,ref,thread):
    binding=read(root/'Operations'/'Threads'/f'{role}.json')
    if (binding.get('role'),binding.get('ref'),binding.get('thread'))!=(role,ref,str(thread)):
        raise SystemExit('Resume blocked. This UUID is not registered to '+role+' and '+ref)

def register(root,run,role,ref,thread):
    thread=str(uuid.UUID(thread))
    folder=root/'Operations'/'Threads'
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for path in folder.glob('*.json'):
            if path.stem!=role and read(path).get('thread')==thread:
                raise SystemExit('Thread already belongs to a different role')
        previous=read(folder/(role+'.json'))
        if previous and previous.get('thread')!=thread and not read(run/'intent.json').get('fresh'):
            raise SystemExit('A different thread already owns the role. Review before recovery.')
        record=dict(thread=thread,role=role,ref=ref,run=run.name,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
        write(folder/(role+'.json'),record)
        return record

def metadata(thread):
    home=Path(os.getenv('CODEX_HOME',Path.home()/'.codex'))
    try:
        with sqlite3.connect((home/'state_5.sqlite').as_uri()+'?mode=ro',uri=True,timeout=1) as db:
            db.row_factory=sqlite3.Row
            row=db.execute('SELECT model,reasoning_effort,thread_source,cwd,agent_role FROM threads WHERE id=?',(thread,)).fetchone()
            return dict(row) if row else {}
    except sqlite3.Error:
        return {}

def startup_lock(root,role,copy=False):
    lock=(root/'Operations'/'.startup.lock').open('a+')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        lock.seek(0)
        owner=lock.read().strip()
        if copy and owner==role:
            lock.close()
            return None
        raise SystemExit('Finish the pending check-in before starting another role: '+owner)
    lock.seek(0)
    lock.truncate()
    lock.write(role)
    lock.flush()
    return lock

def require_initial_head(before,baseline,resume,fresh):
    if not (resume or fresh) and before!=baseline:
        raise SystemExit('Initial Delta differs from baseline. Review history before deliberate --fresh recovery.')

def confirm_reads(run,ref,expected,mcp_id,build):
    if mcp_id!=expected:raise SystemExit('MCP revision differs from launch. Stop before editing.')
    cli=json.loads(subprocess.check_output(['vepo','read',ref,'vepo.toml','--json'],timeout=30))
    if cli.get('delta_id')!=expected:raise SystemExit('CLI revision differs from launch.')
    labels={'role':(run.parent.name,), 'run':(run.name,)}
    labels.update({k:(ref,expected) for k in ('ref','ref_name','delta','delta_id')})
    needed={('command','read'),('mcp_tool','vepo_read')}
    for path in (run/'work/events').glob('*.jsonl'):
        with path.open('rb') as f:
            for line in f:
                try: e=json.loads(line)
                except ValueError:continue
                if not isinstance(e,dict) or e.get('schema')!=1 or e.get('outcome')!='ok' or e.get('build')!=build:continue
                if any(k in e and e[k] not in allowed for k,allowed in labels.items()):continue
                if e.get('kind')=='command' and e.get('command')=='read':needed.discard(('command','read'))
                if e.get('kind')=='mcp_tool' and e.get('tool')=='vepo_read':needed.discard(('mcp_tool','vepo_read'))
    if needed:raise SystemExit('Missing successful runtime read evidence for '+str(sorted(needed)))
    return cli['delta_id']

def main():
    root=Path(__file__).resolve().parents[1]
    role=os.environ.get('VFR_ROLE')
    if len(sys.argv)!=3 or sys.argv[1]!=role:raise SystemExit('Role mismatch. Stop and check this window and prompt.')
    if not role or not os.getenv('CODEX_THREAD_ID') or not os.getenv('VFR_RUN'):
        raise SystemExit('Run check-in inside the primary research session.')
    run=Path(os.environ['VFR_RUN'])
    ref=json.loads((root/'BASELINE.json').read_text())['programs'][role]['ref']
    launch=read(run/'verified.json')
    if (run.parent!=root/'Operations'/'Runs'/role or launch.get('role')!=role or launch.get('ref')!=ref
            or os.getenv('VEPO_DELTA')!=ref or (run/'exit.json').exists()):
        raise SystemExit('Role, Slot or launch receipt mismatch')
    thread=str(uuid.UUID(os.environ['CODEX_THREAD_ID']))
    live=metadata(thread)
    if live.get('agent_role') or live.get('thread_source') not in (None,'user'):
        raise SystemExit('Only the top-level user session should check in')
    if str(launch['slot'])!=os.environ.get('VEPO_SLOT') or Path(os.environ.get('VEPO_DATA_DIR',''))!=run/'work':
        raise SystemExit('Slot or data directory differs from registered launch.')
    if launch['mode']=='resume':
        validate(root,role,ref,thread)
    elif live.get('cwd') and Path(live['cwd']).resolve()!=Path(os.environ['VEPO_SLOT_DIR']).resolve():
        raise SystemExit('New thread working directory differs from launch Slot')
    if not live.get('model') or not live.get('reasoning_effort') or live.get('thread_source')!='user':
        raise SystemExit('Live model or primary thread metadata unavailable. Retry check-in when ready.')
    if (live['model'],live['reasoning_effort'])!=(launch['model'],launch['effort']):
        raise SystemExit('Live model or effort differs from launch request. Review before spending more.')
    cli_id=confirm_reads(run,ref,launch['head'],sys.argv[2],launch['build'])
    record=register(root,run,role,ref,thread)
    record.update(slot=launch['slot'],model=live['model'],effort=live['reasoning_effort'],
                  cli_id=cli_id,mcp_id=sys.argv[2])
    write(run/'checkin.json',record)
    print(json.dumps(record))

if __name__=='__main__':main()
