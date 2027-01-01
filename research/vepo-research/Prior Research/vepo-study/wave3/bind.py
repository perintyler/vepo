import json,subprocess as sp,hashlib,sys
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parent
runner=root/'union'
def cli(*args,data=None):return sp.check_output([runner,*args],input=data)
def head(name):
 rows=json.loads(cli('op','log','--ref',name,'-l','1','--json'))
 return rows[0]['new_delta_id'] if rows else None
def seed(name):
 return (root/('union.id' if names[name][0]=='plain' else 'meter/shared/kernel.id')).read_text().strip()
names=json.loads((base/'assignment.json').read_text())
prefix='three.psur2dmR-wave3-'
context=['crates/vepo-direct/src/'+x+'.rs'for x in ['lib','namespace','source']]+['crates/vepo-project/src/syntax.rs','crates/vepo-project/src/syntax/tests.rs']
def path(letter):return 'research/spacecalc/'+letter+'.py'
def submit(name,letters):
 tag=prefix+name
 if not head(tag):cli('fork',seed(name),tag)
 pin=head(tag)
 for c in letters:
  s=(base/'scored'/name/(c+'.py')).read_bytes()
  if not cli('ls',pin,path(c)).strip():
   cli('edit',tag,path(c),'--stdin','--expected-delta-id',pin,data=s)
   pin=head(tag)
  assert cli('read',pin,path(c))==s
 return pin
def integrate(team,members):
 tag=prefix+team
 pins=[head(prefix+n) for n in members]
 if len(pins)==1:return pins[0]
 if not head(tag):cli('compose',*pins,'--as',tag,'--fail-on-conflict')
 pin=head(tag)
 assert '0 conflicts)' in cli('diff',pin).decode().splitlines()[0]
 return pin
def request(name,pin,letters):
 return dict(tag=name,deltas=[pin],paths=context+[path(c)for c in letters])
def save(name,data):
 (base/name).write_text(json.dumps(data,indent=1))
if __name__=='__main__':
 if 'fork' in sys.argv:
  for name in names:
   parent=seed(name)
   if not head(prefix+name):cli('fork',parent,prefix+name)
   assert head(prefix+name)==parent
  sys.exit(0)
 rows=[request('baseline',parent,'')]
 for name,(model,n,letters) in names.items():
  submitted=''.join(c for c in letters if (base/'scored'/name/(c+'.py')).exists())
  rows.append(request(name,submit(name,submitted),submitted))
 for model in ['sol','luna']:
  for n in (1,2,4):
   team=model+str(n)
   group=[tag for tag,t in names.items() if t[:2]==[model,n]]
   pin=integrate(team,group)
   for tag in group:
    for c in names[tag][-1]:
     if not (base/'scored'/tag/(c+'.py')).is_file():continue
     leaf=json.loads(cli('read',pin,path(c),'--json'))
     assert not leaf['executable'] and leaf['content'].encode()==(base/'scored'/tag/(c+'.py')).read_bytes()
   rows.append(request(team,pin,''.join(c for c in 'ABCD' if any((base/'scored'/t/(c+'.py')).exists() for t in group))))
 save('batch.json',rows)
