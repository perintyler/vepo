import subprocess as sp,tempfile,sys,os,shutil,json,datetime as dt
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    for name in ['record.py','catalog-times.py']:
        shutil.copyfile(Path(__file__).resolve().parent/name,root/name)
    def run(args,rc):
        x=sp.run([sys.executable,'-B','record.py','--revision','test','--purpose','fixture','--method','smoke check',*args],cwd=root,capture_output=True)
        assert x.returncode==rc,(x.returncode,x.stderr)
    (root/'probe.json').write_text('{"start":{"time":"2026-12-15T15:00:00-05:00"}}')
    run(['--evidence','probe.json','--',sys.executable,'-c','print("not logged")'],0)
    run(['--',sys.executable,'-c','raise SystemExit(7)'],7)
    run(['--note','hold release'],0)
    run(['--evidence','../outside','--note','outside'],2)
    run(['--evidence','timeline.jsonl','--',sys.executable,'-B','catalog-times.py'],0)
    events=[json.loads(x) for x in (root/'events.jsonl').read_text().splitlines()]
    assert len(events)==7 and events[1]['sha256']['probe.json'] and events[3]['exit_code']==7
    assert events[4]['finding']=='hold release' and 'not logged' not in str(events)
    for k in [0,2,5]:
        assert events[k]['id']==events[k+1]['id'] and events[k]['started_utc']<=events[k+1]['finished_utc']
    assert json.loads((root/'timeline.jsonl').read_text())['first_embedded_utc']=='2026-12-15T20:00:00Z'
print("UTC conversion, pairing, exit code, observation, scoped evidence, digest and output privacy passed")
