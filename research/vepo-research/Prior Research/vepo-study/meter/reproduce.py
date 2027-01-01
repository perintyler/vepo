"""Execute the archived Python submissions. Use an isolated environment."""
import hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
r=Path(__file__).resolve().parent
s=r/'shared'
if not __debug__: raise SystemExit("Enable assertions")
def run(*args,cwd=r):
    return subprocess.check_output([sys.executable,'-B',*args],cwd=cwd,env=dict(os.environ,PYTHONPATH=str(s) if cwd==s else ''))
def arm(d):
    for line in (d/'protocol.sha').read_text().splitlines():
        sha,f=line.split('  ')
        assert hashlib.sha256((d/f).read_bytes()).hexdigest()==sha,f
    paths=sorted(str(p.relative_to(d))for p in (d/'scored').glob('*/*.py'))
    out=run('frozen.py' if d==r else '../frozen.py',*paths,cwd=d)
    def grades(data):
        return {x['path']:x for x in map(json.loads,data.splitlines())}
    assert grades(out)==grades((d/'grades.jsonl').read_bytes()),d
    assert json.loads(run('analyze.py',cwd=d))==json.loads((d/'summary.json').read_bytes())
    assert json.loads(run(str(r/'transfer/check.py'),'selected',cwd=d))==json.loads((r/'transfer/result.json').read_bytes())
    print(len(paths),'submissions, analyses and selected transfer verified',flush=True)
with ThreadPoolExecutor(2) as pool:
    jobs=[pool.submit(arm,d)for d in (r,s)]
    for f in ('transfer/verify.py','joint/test_decisions.py','joint/check_oracle.py','kernel-audit/audit.py'):
        print(run(f).decode(),flush=True)
    assert json.loads(run('test_joint.py'))==json.loads((r/'joint.json').read_bytes())
    for job in jobs: job.result()
print('Joint solver, compiled graph, results and recorded comparisons agree.')
assert json.loads(run('accounting.py'))==json.loads((r/'accounting.json').read_bytes())
print("Usage totals agree.")
