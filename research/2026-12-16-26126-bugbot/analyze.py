import subprocess as sp, json, collections as co
from pathlib import Path
d=Path(__file__).resolve().parent
def get(*args):return sp.check_output(['git',*args],text=True).strip()
threads=sorted(json.loads((d/'roots.json').read_text()),key=lambda t:t['time'])
routed={t['id']:t for t in json.loads((d.parent/'2026-12-16-core-26126/routing.json').read_text())}
assert len(threads)==len(routed)==43 and all(t['rev'].startswith(routed[t['id']]['revision']) for t in threads)
groups=list(dict.fromkeys(t['rev'] for t in threads))
assert len(groups)==28
head='dcccfb395bcf3fc126175da29c32adb2be03b3f4'
chain=get('rev-list','--first-parent','--max-count=150',head).splitlines()
bases={rev:get('merge-base',rev,'e2c362737e3991e885208ebed7c2bca7bc1f7880') for rev in groups}
trees={}
def blob(rev,path):
 if rev not in trees:
  trees[rev]={k:v.split()[2] for line in get('ls-tree','-r',rev,'--',*set(x['path'] for x in routed.values())).splitlines() if line for v,k in [line.split('\t',1)]}
 return trees[rev].get(path)
assert groups[-1]==head and all(rev in chain for rev in groups)
rows=[]
for t in threads:
 rev=t['rev']
 path=routed[t['id']]['path']
 j=groups.index(rev)
 k=chain.index(rev)
 obj=blob(rev,path)
 assert obj
 row={'id':t['id'],'resolver':t['resolver'],'round':j+1,'unchanged_since_previous':j>0 and blob(groups[j-1],path)==obj,'unchanged_since_first':j>0 and blob(groups[0],path)==obj,'changed_by_next_round':j+1<len(groups) and blob(groups[j+1],path)!=obj,'changed_by_end':blob(head,path)!=obj,'changed_on_next_first_parent_commit':k>0 and blob(chain[k-1],path)!=obj,'next_commit_after_comment':k>0 and get('show','-s','--format=%ct',chain[k-1])}
 row['already_in_prior_diff']=j>0 and blob(groups[j-1],path)!=blob(bases[groups[j-1]],path)
 row['same_file_and_base']=row['unchanged_since_previous'] and row['already_in_prior_diff'] and blob(bases[rev],path)==blob(bases[groups[j-1]],path)
 row['same_file_and_first_base']=row['unchanged_since_first'] and blob(bases[rev],path)==blob(bases[groups[0]],path) and obj!=blob(bases[rev],path)
 row['unchanged_throughout']=row['same_file_and_base'] and all(blob(commit,path)==obj for commit in chain[k:chain.index(groups[j-1])+1])
 rows.append(row)
from datetime import datetime
for r,t in zip(rows,threads):
 ts=r.pop('next_commit_after_comment')
 r['changed_immediately_after_comment']=bool(ts and r['changed_on_next_first_parent_commit'] and int(ts)>datetime.fromisoformat(t['time'].replace('Z','+00:00')).timestamp())
for key in ['all','bot','author']:
 rr=[x for x in rows if key=='all' or x['resolver']==key]
 print(key,len(rr),{k:sum(x[k] for x in rr) for k in rows[0] if isinstance(rows[0][k],bool)})
print('single finding rounds',sum(v==1 for v in co.Counter(t['rev'] for t in threads).values()))
print('same patch and next commit',sum(x['same_file_and_base'] and x['changed_immediately_after_comment'] for x in rows))
print('out of 27 later positive rounds, same diff at least once',len({x['round'] for x in rows if x['same_file_and_base']}))
print('rounds chronologically ordered',all(chain.index(groups[i-1])>chain.index(groups[i]) for i in range(1,len(groups))))
print('first 6',[x['id'] for x in rows if x['same_file_and_first_base']])
print('example',[x for x in rows if x['id']=='4803458466'])
print('first round',sum(t['rev']==groups[0] for t in threads),'resolved',sum(t['closed'] for t in threads))
print('rounds with changed file',len({x['round'] for x in rows if x['changed_by_next_round']}))
(d/'results.json').write_text(json.dumps(rows,indent=1)+'\n')
