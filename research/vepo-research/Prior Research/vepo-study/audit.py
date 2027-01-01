import sys,json,subprocess as sp,collections,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
def head(name):
 return json.loads(sp.check_output([root/'control','op','log','--ref',name,'-l','1','--json']))[0]['new_delta_id']
def pin(tag,names,paths):
 ids=[head(n) for n in names]
 return dict(tag=tag,names=names,deltas=ids,paths=paths)
def freeze():
 names=['ci66-'+n for n in 'watch plan docs handoff restart virtual'.split()]
 types=['crates/vepo-mcp/src/'+p for p in ('flow.rs','flow/identity.rs','flow/plan.rs','lib.rs','shared.rs')]+['examples/integration/motion.py']
 rows=[pin('authors'+str(k),names[:k],types) for k in (1,2,4,6)]
 rows.append(pin('distinct_bases',[names[0],'ci66-safe','three.psur2dmR-main'],types[:1]))
 rows.append(pin('mixed_failure',names,['examples/integration/watch.py']))
 return rows
def collect(binary,rows):
 for row in rows:
  inputs={k:row[k] for k in ('paths','deltas')}
  r=sp.run([root/binary,'syntax','--stream'],input=json.dumps(inputs)+'\n',capture_output=True,text=True,check=True)
  out=json.loads(r.stdout)
  assert 'error' not in out,out
  results=out['report']['results']
  assert [v['delta_id'] for v in results]==row['deltas']
  calls=[]
  for s in r.stderr.splitlines():
   if s.startswith('ACQUIRE '):
    _,oid,kind,n=s.split()
    calls.append([oid,kind,int(n)])
   elif s:raise ValueError(s)
  counts=collections.Counter(k for oid,k,n in calls)
  digest=hashlib.sha256(json.dumps(out['report'],sort_keys=True).encode()).hexdigest()
  yield dict(**row,calls=calls,n=len(calls),distinct=len(set(c[0] for c in calls)),counts=counts,sha=digest,parses=out['parses'],statuses=[v['status'] for v in results])
if __name__=='__main__':
 f=root/sys.argv[1]
 if sys.argv[2]=='freeze':
  with f.open('x') as w:json.dump(freeze(),w,indent=2)
 else:
  for b in sys.argv[2:]:
   rows=list(collect(b,json.loads(f.read_text())))
   (root/(b+'.'+f.name)).write_text(json.dumps(rows,indent=1))
   for r in rows:print(b,r['tag'],r['parses'],r['n'],r['distinct'],dict(r['counts']),r['sha'][:9],dict(collections.Counter(r['statuses'])))
