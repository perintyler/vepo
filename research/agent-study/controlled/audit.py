"""Recheck source provenance, budget arithmetic, memory scope and actual experiment records."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,collections
D=Path(__file__).resolve().parent
def lines(p):return [json.loads(line) for line in p.read_text().splitlines()] if p.exists() else []
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f in (D/'frozen.sha',D/'bin/SHA256'):
 for line in f.read_text().splitlines():
  digest,path=line.split(maxsplit=1)
  assert sha(Path(path))==digest,path
hashes={}
for p in sorted((D/'cases').glob('*/task.json')):
 q=read(p)
 args=['git','-C',os.environ['STUDY_VEPO_REPO']] if q['repo']=='vepo' else ['git','--git-dir='+os.environ['STUDY_MORE_GIT']]
 for src in (p.parent/'public').rglob('*'):
  if not src.is_file() or src.name=='check.py':continue
  fp=str(src.relative_to(p.parent/'public'))
  original=subprocess.check_output(args+['show',q['revision']+':'+fp])
  assert src.read_bytes()==original,src
  hashes[str(src.relative_to(D))]=sha(src)
threads=set();issues=[];counts=collections.Counter();activity=[]
for p in sorted((D/'runs').glob('*/*/*/result.json')):
 r=read(p);d=p.parent
 name=str(d.relative_to(D))
 events=lines(d/'events.jsonl')
 assert events[0]['type']=='thread.started',name
 tid=events[0]['thread_id']
 assert tid not in threads
 threads.add(tid)
 if r['usage']:
  assert events[-1]['usage']==r['usage']
 else:issues.append([name,events[-1]['type']])
 assert lines(d/'executions.jsonl')==r['trials']
 for trial in r['trials']:
  if r['arm']=='A':assert 'batch' not in trial
  else:
   batch=read(d/(trial['batch']+'.json'))
   assert batch['planner']['reused']==0
   group=[t for t in r['trials'] if t['batch']==trial['batch']]
   assert [i['check']['outcome'] for i in batch['rows']]==[t['verdict'] for t in group]
   assert [i['mask'] for i in batch['rows']]==[1<<i for i in range(len(group))]
   assert batch['planner']['executed']==len(group)
 for e in lines(d/'trace.jsonl'):
  counts[e['args'][0]]+=1
  activity.append(dict(run=name,command=e['args'][0],us=e['duration_us'],exit=e['exit_code']))
 mem=read(d/'memory.json')
 if r['arm']!='C':assert mem==[]
 for item in mem:
  assert item['id'][0]==r['task'][0] and int(item['id'][1])<int(r['task'][1])
  older=read(D/'runs'/r['rep']/item['id']/'C'/'result.json')
  assert item['agent_note']==older['answer'][:520] and item['revision']==older['revision'][:12]
  assert item['public_runs']==[[x['verdict'],x['ms'],x['output'][:100]] for x in older['trials']]
 assert len(mem)==len(r['memory'])
 if mem:assert json.dumps(mem) in (d/'prompt').read_text()
 if r['sha']:assert sha(d/'submission.py')==r['sha']
 if (d/'grade.json').is_file() and r['sha']:assert read(d/'grade.json')['artifact']==r['sha']
print(len(hashes),'source files match historical revisions',len(threads),'unique sessions',dict(counts),issues)
(D/'audit.json').write_text(json.dumps(dict(sources=hashes,threads=len(threads),operations=counts,issues=issues),indent=2))
(D/'operations.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in activity))
