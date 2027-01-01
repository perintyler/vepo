"""Run all non-inference native shim checks. Requires all roles to be closed."""
import concurrent.futures, json, subprocess, sys
from usage import summary
from pathlib import Path
root=Path(__file__).resolve().parents[1]
roles=json.loads((root/'BASELINE.json').read_text())['programs']
options=sys.argv[1:]
if options not in ([],['--dangerously-bypass-approvals-and-sandbox']):raise SystemExit('Unexpected test option')
def check(role):
    result=subprocess.run([root/'start',role,'--test',*options],text=True,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr+result.stdout)
    run=Path(result.stdout.split(' telemetry ',1)[1].splitlines()[0])
    assert run.parent==root/'Operations'/'Tests'/role
    data=summary(role,run)
    assert data['launch']['bypass']==bool(options)
    assert data['launch']['model']==roles[role]['model']
    assert data['launch']['threads']==roles[role]['threads']
    assert data['exit']['head']==data['launch']['head']
    assert data['launch']['role']==role and data['launch']['ref']==roles[role]['ref']
    assert data['launch']['effort']==roles[role]['effort']
    assert data['operations']=={'read':1,'vepo_read':1},data
    assert not data['alerts'] and not data['failures'] and not data['bypasses'],data
    print('PASS',role,data['launch']['effort'],data['builds'],data['launch']['slot'],flush=True)
with concurrent.futures.ThreadPoolExecutor(len(roles)) as pool: list(pool.map(check,roles))
