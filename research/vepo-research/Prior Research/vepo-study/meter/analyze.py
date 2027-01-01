"""Analyze archived inference counters, frozen author batches and validation outcomes."""
from pathlib import Path
import json,hashlib,itertools
from collections import Counter
base=Path(__file__).resolve().parent
def read(name):return json.loads((base/name).read_bytes())
def usage(names):
 v=Counter()
 for n in names:
  item=counters[n]
  row=item['usage']
  assert row['total_tokens']==item['db_total']==row['input_tokens']+row['output_tokens']
  assert row['output_tokens']>=row['reasoning_output_tokens'] and row['cache_write_input_tokens']==0
  v.update(row)
 uncached=v['input_tokens']-v['cached_input_tokens']
 return dict(raw=v['total_tokens'],noncached=uncached+v['output_tokens'],uncached_input=uncached,cached=v['cached_input_tokens'],output=v['output_tokens'])
def sensitivity(u):
 return {f'{c:g}/{o}':round(u['uncached_input']+u['cached']*c+u['output']*o,2)for c,o in itertools.product([0,.1,1],[1,4,10])}
def indexed(name):return {r['tag']:r for r in read(name+'.json')}
if __name__=='__main__':
 counters=read('authors.json')
 teams=read('assignment.json')
 marks={Path(r['path']).parent.name+Path(r['path']).stem:r for r in map(json.loads,(base/'grades.jsonl').read_text().splitlines())}
 previous={str(w):usage(names)for w,names in [(1,['t0']),(2,['t1','t2']),(4,['t3','t4','t5','t6'])]}
 requests=read('batch.json')
 clean={}
 data={v:indexed(v)for v in ('count0','countchecked','countunion')}
 for spec,report in zip(requests,read('reports.json'),strict=True):
  tag=spec['tag']
  info=report['report']['results'][0]
  assert spec['deltas']==[info['delta_id']]
  assert [x['path']for x in info['files']]==spec['paths']
  if tag=='baseline':context=info['files'][:5]
  assert info['files'][:5]==context
  clean[tag]=[Path(x['path']).stem for x in info['files'][5:] if not x['issue'] and not x['executable']]
  for v,d in data.items():
   row=d[tag]
   assert all(row[k]==s for k,s in spec.items())
   assert row['n']==len(row['calls']) and row['sha']==hashlib.sha256(json.dumps(report['report'],sort_keys=True).encode()).hexdigest()
   assert set(map(tuple,row['calls']))==set(map(tuple,data['count0'][tag]['calls']))
 result={}
 for m,n in itertools.product(('sol','luna'),(1,2,4)):
  team=m+str(n)
  members=[key for key,(model,width,tasks)in teams.items()if (model,width)==(m,n)]
  assert len(members)==n
  points={};storage=0
  for key in members:
   assert counters[key]['model']=={'sol':'gpt-6.2-sol','luna':'gpt-6-luna'}[m]
   for letter in teams[key][2]:
    if not (base/'scored'/key/(letter+'.py')).exists():
     points[letter]=0
     continue
    mark=marks[key+letter]
    size=(base/'scored'/key/(letter+'.py')).stat().st_size
    passed=mark['small'] and size<=4000 and letter in clean[key] and letter in clean[team]
    points[letter]=int(passed)*(1+int(mark['wide'] and key+letter not in read('wide-exclusions.json')))
    storage+=size
  assert set(points)==set('ABCD')
  total=sum(points.values())
  u=usage(members)
  inference={cap:total if u['noncached']<=cap and u['raw']<=250000 and storage<=16000 else 0 for cap in (4000,8000,12000,16000,24000)}
  batches=members+[team]
  costs={};incidence={}
  for v,d in data.items():
   edges={}
   for t in batches:
    for oid,kind,amount in d[t]['calls']:
     edges.setdefault(oid,Counter())[t]+=1
   calls=sum(d[t]['n']for t in batches)
   costs[v]=dict(calls=calls,objects=len(edges),bytes=sum(x[2]for t in batches for x in d[t]['calls']),scores={cap:(inference[16000] if calls<=cap else 0)for cap in (100,150,200,250,300)})
   incidence[v]=edges
  result[team]=dict(members=members,points=points,score=total,delivered_bytes=storage,usage=u,weights=sensitivity(u),inference_scores=inference,verification=costs,edges=incidence)
 eligible=[key for key,r in result.items() if r['inference_scores'][16000]==8]
 selected=min(eligible,key=lambda k:(result[k]['usage']['raw'],k)) if eligible else None
 print(json.dumps(dict(selected=selected,prior=previous,teams=result),indent=1))
