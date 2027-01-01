"""Validate complete report equivalence, cost vectors and per-author incidence graphs."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import json, sys, hashlib, subprocess
R=Path(__file__).resolve().parent
def load(name):
 return json.loads((R/name).read_text())
def measure(variant):
 sets={}
 for workload in ('dev','wave1','width','future'):
  source=load(workload+'.json')
  data=load(variant+'.'+workload+'.json')
  control=load('count0.'+workload+'.json')
  assert len(data)==len(source)==len(control)
  for spec,row,ref in zip(source,data,control):
   assert all(row[k]==ref[k]==val for k,val in spec.items())
   assert all(row[k]==ref[k] for k in ('sha','statuses','parses','distinct')), (row['tag'],variant)
   assert set(map(tuple,row['calls']))==set(map(tuple,ref['calls']))
   assert len(row['calls'])==row['n'] and row['counts']==Counter(k for _,k,_ in row['calls'])
   assert row['tag'] not in sets
   sets[row['tag']]=row
 return sets
def author_graph(rows,n):
 names=['t%d'%i for i,(m,_,_) in enumerate(load('width/groups.json')) if m==n]
 edges=defaultdict(Counter)
 for name in names:
  for oid,kind,size in rows[name]['calls']:
   edges[kind+'/'+oid][name]+=1
 pairs={ab for counts in edges.values() for ab in combinations(sorted(counts),2)}
 reads=sum(sum(e.values()) for e in edges.values())
 units={tag:sum(r['passed'] for r in outcomes if r['path'].split('/')[0]==tag) for tag in names}
 assert all(units[name]==len(rows[name]['paths'])-5 for name in names)
 curve={}
 members=sorted(names,key=lambda t:groups[int(t[1:])][1])
 for limit in [50,100,150,200,250]:
  used=points=0
  for tag in members:
   cost=rows[tag]['n']
   if used+cost>limit:break
   used+=cost
   points+=units[tag]
  curve[limit]=[points,used]
 return dict(members=members,object_edges=edges,pairs=len(pairs),distinct=len(edges),reads=reads,
             prefix_curve=curve,repeated=reads-len(edges),units=sum(units.values()),integrated=rows['full'+str(n)]['n'])
def validate():
 for line in (R/'width/frozen').read_text().splitlines():
  digest,filename=line.split()
  assert hashlib.sha256((R/'width'/filename).read_bytes()).hexdigest()==digest
 inputs=sorted((R/'width').glob('t?/*.py'))
 assert len(inputs)==12
 for path in inputs:
  assert path.stat().st_size<=1800
 assert len(outcomes)==12 and all(r['passed'] for r in outcomes)
 assert {r['path'] for r in outcomes}=={str(p.relative_to(R/'width')) for p in inputs}
 for reply,spec in zip(load('syntax-width.json'),load('width.json'),strict=True):
  assert [x['delta_id'] for x in reply['results']]==spec['deltas']
  assert hashlib.sha256(json.dumps(reply,sort_keys=True).encode()).hexdigest()==next(row['sha'] for row in load('count0.width.json') if row['tag']==spec['tag'])
  for result in reply['results']:
   files=result['files']
   assert [f['path'] for f in files]==spec['paths']
   assert files[:5]==load('baseline-files.json')
   assert all(f['issue'] is None for f in files[5:])
if __name__=='__main__':
 groups=load('width/groups.json')
 outcomes=list(map(json.loads,(R/'width/results.jsonl').read_text().splitlines()))
 validate()
 variants=sys.argv[1:] or ['count0','countchecked','countverified','countchild','countunion']
 result={}
 for variant in variants:
  rows=measure(variant)
  graphs={n:author_graph(rows,n) for n in (1,2,4)}
  result[variant]=dict(costs={tag:dict(calls=r['n'],objects=r['distinct'],bytes=sum(c[2] for c in r['calls']),types=r['counts']) for tag,r in rows.items()},width=graphs)
  assert rows['distinct_bases']['n']<=50
 print(json.dumps(result,indent=1))
