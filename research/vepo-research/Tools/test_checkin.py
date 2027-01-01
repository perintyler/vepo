"""Exercise the real check-in command with private model metadata and live read-only Vepo probes."""
import json,os,shutil,sqlite3,subprocess,tempfile,uuid
from pathlib import Path
from binding import read,write,validate,require_initial_head,startup_lock
from probe import call
from usage import summary
source=Path(__file__).resolve().parents[1]
role='director'
config=read(source/'BASELINE.json')
program=config['programs'][role]
ref=program['ref']
def reject(fn,*args):
    try:fn(*args)
    except SystemExit:return
    raise AssertionError('Unexpected success')
with tempfile.TemporaryDirectory() as d:
    root=Path(d).resolve()
    (root/'Tools').mkdir()
    (root/'Operations').mkdir()
    for name in ('Tools/binding.py','BASELINE.json','check-in'):shutil.copy2(source/name,root/name)
    first=startup_lock(root,role)
    reject(startup_lock,root,'algebra')
    reject(startup_lock,root,'algebra',True)
    assert startup_lock(root,role,True) is None
    first.close()
    startup_lock(root,'algebra').close()
    reject(require_initial_head,'changed',config['baseline'],False,False)
    require_initial_head('changed',config['baseline'],False,True)
    thread=str(uuid.uuid4())
    registry=root/'Operations/Threads/director.json'
    with sqlite3.connect(root/'state_5.sqlite') as db:
        db.execute('CREATE TABLE threads(id,model,reasoning_effort,thread_source,cwd,agent_role)')
        db.execute("INSERT INTO threads VALUES(?,?,?,'user',?,NULL)",(thread,'wrong',program['effort'],str(Path.cwd())))
    for i in range(3):
        run=root/'Operations/Runs'/role/str(i)
        run.mkdir(parents=True)
        env=dict(os.environ,VFR_ROLE=role,VFR_RUN=str(run),VEPO_DATA_DIR=str(run/'work'),VEPO_TRACE_LOG='',VEPO_DELTA=ref,VEPO_BIN=shutil.which('vepo'),VEPO_SLOT='99',VEPO_SLOT_DIR=str(Path.cwd()),CODEX_HOME=str(root),CODEX_THREAD_ID=thread)
        if i:
            validate(root,role,ref,thread)
            assert read(registry)['run']==str(i-1)
        mcp=call('vepo_read',dict(delta=ref,path='vepo.toml'),env)
        expected=mcp['delta_id']
        event=next(json.loads(l) for p in (run/'work/events').glob('*.jsonl') for l in p.read_text().splitlines() if json.loads(l).get('tool')=='vepo_read')
        launch=dict(program,role=role,head=expected,mode='start' if not i else 'resume',slot='99',build=event['build'])
        write(run/'verified.json',launch)
        def invoke(*args,success=False):
            before=read(registry)
            result=subprocess.run([root/'check-in',*args],text=True,capture_output=True,env=env)
            assert (result.returncode==0)==success,result.stderr
            if not success:
                assert read(registry)==before and not (run/'checkin.json').exists()
        if not i:
            invoke(role,expected)
            with sqlite3.connect(root/'state_5.sqlite') as db:db.execute('UPDATE threads SET model=?',(program['model'],))
        invoke('algebra',expected)
        invoke(role,'0'*64)
        invoke(role,expected,success=True)
        assert read(registry)['run']==str(i)
        assert not summary(role,run)['alerts'],summary(role,run)
        write(run/'exit.json',dict(code=0,head=expected))
    print('PASS shell argument forwarding, lock, initial head, rejected model/role/ID, CLI + MCP, two simulated resumes')
