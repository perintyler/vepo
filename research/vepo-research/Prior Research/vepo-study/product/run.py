"""Transfer the real Python submissions into a finite, independently checkable product."""
import hashlib, itertools, json, math, sys, subprocess, tempfile
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'oracle'))
from oracle import Fixture
width=root/'width'
axes='ABCD'
paths=[x+'.py' for x in axes]
files=sorted(width.glob('t?/*.py'))
assert len(files)==12
runner=Path(sys.argv[1]).resolve(strict=True)
verifier=width/'validator.py'
def validate(sources):
 lines=subprocess.check_output([sys.executable,'-B',verifier,*sources],text=True).splitlines()
 assert len(lines)==len(sources)
 return {r['path']:r['passed'] for r in map(json.loads,lines)}
passed=validate(files)
options=[[p for p in files if p.name==name and passed[str(p)]] for name in paths]
assert all(len(row)==3 for row in options)
def label(p):return p.parent.name+p.stem
def size(p):return p.stat().st_size
def total(items):return sum(map(size,items))
cheapest=[min(row,key=lambda p:(size(p),label(p))) for row in options]
bound=total(cheapest)
# Sparse cardinality table by aggregate. No candidate enumeration.
counts={0:1}
for row in options:
 out=Counter()
 for p in row:
  for cost,n in counts.items():
   if cost+size(p)<=bound:out[cost+size(p)]+=n
 counts=out
n=math.prod(map(len,options))
with tempfile.TemporaryDirectory() as tmp:
 f=Fixture(Path(tmp),runner)
 f.git('init','-qb','main')
 f.git('config','user.name','Product')
 f.git('config','user.email','product@example.invalid')
 f.write('anchor.rs','anchor')
 f.git('add','anchor.rs')
 f.git('commit','-qm','fixture')
 f.vepo('init')
 f.vepo('new','seed')
 seed=f.pin('seed')
 info={}
 for p in files:
  key=label(p)
  f.vepo('fork',seed,key)
  f.vepo('edit',key,p.name,'--expected-delta-id',seed,'--stdin',stdin=p.read_text())
  info[key]=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pin=f.pin(key),bytes=size(p))
 def verify(row,ref):
  inputs=[info[label(p)]['pin'] for p in row]
  f.vepo('compose',*inputs,'--as',ref,'--fail-on-conflict')
  pin=f.pin(ref)
  report=json.loads(f.vepo('syntax','--delta',pin,'--json',*paths))['results'][0]
  assert report['delta_id']==pin and report['status']=='clean'
  assert [r['path'] for r in report['files']]==paths
  for p in row:
   leaf=json.loads(f.vepo('read',pin,p.name,'--json'))
   assert leaf['content'].encode()==p.read_bytes() and not leaf['executable']
  return dict(pin=pin,selection=list(map(label,row)),bytes=total(row))
 best=verify(cheapest,'winner')
 staged=Path(tmp)/'staged'
 staged.mkdir()
 for p in cheapest:(staged/p.name).write_text(f.vepo('read',best['pin'],p.name))
 assert all(validate(sorted(staged.glob('*.py'))).values())
 rows=[verify(combo,'oracle-'+str(i)) for i,combo in enumerate(itertools.product(*options))]
 assert len(rows)==n and min(r['bytes'] for r in rows)==bound
 assert sum(counts.values())==sum(r['bytes']<=bound for r in rows)<n
 print(json.dumps(dict(binary=hashlib.sha256(runner.read_bytes()).hexdigest(),seed=seed,inputs=info,selected=best,passed=n,within_bound=sum(counts.values()),oracle=rows),indent=2))
