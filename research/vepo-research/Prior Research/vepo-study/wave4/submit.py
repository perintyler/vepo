import json,subprocess as sp,hashlib,sys
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parent
runner=root/'union'
def cli(*args,data=None):return sp.check_output([runner,*args],input=data)
def head(name):
 rows=json.loads(cli('op','log','--ref',name,'-l','1','--json'))
 return rows[0]['new_delta_id'] if rows else None
names=json.loads((base/'assignment.json').read_text())
parent=(root/'union.id').read_text().strip()
prefix='three.psur2dmR-wave4-'
files=dict(P='proc_sampler',Q='queue_report',R='replay_trace',B='bench_guard')
def paths(letters):
 return [f+'.py' for c in letters for f in (files[c],'test_evidence_'+c)]
def save(name,data):
 (base/name).write_text(json.dumps(data,indent=1))
def verify(pin,p,raw):
 v=json.loads(cli('read',pin,'scripts/'+p,'--json'))
 assert v['executable']==(p=='replay_trace.py') and v['content'].encode()==raw,p
 return dict(sha=hashlib.sha256(raw).hexdigest(),mode=v['executable'])
def submit(k):
 tag=prefix+k
 pin=head(tag)
 d=base/'code'/k
 for p in paths(names[k][1]):
  if not (d/p).is_file():continue
  raw=(d/p).read_bytes()
  if cli('ls',pin,'scripts/'+p).strip():
   old=cli('read',pin,'scripts/'+p)
   if old==raw:continue
   assert old==(base/'base'/p).read_bytes()
  cli('edit',tag,'scripts/'+p,'--expected-delta-id',pin,'--stdin',data=raw)
  pin=head(tag)
  verify(pin,p,raw)
 print(pin)
if __name__=='__main__':
 if sys.argv[1]=='init':
  for k,(t,letters) in names.items():
   if not head(prefix+k):cli('fork',parent,prefix+k)
   assert head(prefix+k)==parent
   d=base/'code'/k;d.mkdir(exist_ok=True,parents=True)
   for p in paths(letters)[::2]:
    raw=(base/'base'/p).read_bytes()
    verify(parent,p,raw)
    if not (d/p).exists():(d/p).write_bytes(raw)
 else:submit(sys.argv[1])
