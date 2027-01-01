from experiment import *
from collections import defaultdict
def load(n):return read((common if n in ['usage','filter','allocation'] else base)/(n+'.json'))
def verify():
    receipts=load('receipts')
    assert allocation()==load('allocation')
    for k,r in receipts.items():
        people=[k]if k in authors else members[k]
        assert r['files']=={f:dict(sha=sha(b),size=len(b))for p in people for f,b in submitted(p).items()}
    for job,row,*runs in zip(*[load(k)for k in ['batch','reports','count0','countchecked','countunion']],strict=True):
        report=row['report']
        one,=report['results']
        k=job['tag']
        assert job['deltas']==[one['delta_id']]==[receipts[k]['pin']]
        assert one['status']=='clean'and [f['path']for f in one['files']]==job['paths']
        assert all(not f['issue']for f in one['files'])
        for r in runs:
            assert all(r[f]==v for f,v in job.items()) and r['n']==len(r['calls'])
            assert sha(json.dumps(report,sort_keys=True).encode())==r['sha']
            assert set(map(tuple,r['calls']))==set(map(tuple,runs[0]['calls']))
    for n,(k,c)in load('key').items():assert (base/'review'/(n+'.py')).read_bytes()==submitted(k)[path(k,c)]
def compute():
    verify()
    pool=load('pool')
    banned=load('exclusions')
    viable=sorted(set(scoreable(load('filter')))-set(banned['faults']))
    cap={}
    credit={}
    uncapped={}
    for label,(k,c) in load('key').items():
        cap[label]=len(submitted(k)[path(k,c)])<=3400
        accepted=label not in banned['suites'] and good(pool['ref']['groups'][label])
        uncapped[label]=[v for v in viable if accepted and not good(pool['mutants'][v]['groups'][label])]
        credit[label]=uncapped[label] if cap[label]else []
    def union(keys,grants):return sorted({x for s in keys for x in grants[s]})
    results={}
    for tag,people in members.items():
        ids=[name for name,(k,c) in load('key').items()if k in people]
        valid=[s for s in ids if cap[s]and s not in banned['suites']and good(pool['ref']['groups'][s])]
        tokens=[load('usage')[('v8x' if replicate else 'v8')+k.lower()]['usage']for k in people]
        raw=sum(t['total_tokens']for t in tokens)
        net=raw-sum(t['cached_input_tokens']for t in tokens)
        size=sum(len(v)for k in people for v in submitted(k).values())
        keys=union(ids,credit)
        budgets={str(b):len(keys) if raw<=300000 and net<=b and size<=24000 else 0 for b in (12000,16000,24000,32000)}
        counts={}
        for version in ['count0','countchecked','countunion']:
            calls={r['tag']:r for r in load(version)}
            counts[version]=sum(calls[t]['n']for t in people+[tag])
        results[tag]=dict(people=people,valid=valid,faults=keys,score=budgets['24000'],thresholds=budgets,raw=raw,net=net,size=size,without_file_cap=union(ids,uncapped),requests=counts)
    valid=results['all']['valid']
    best=min((sum((base/'review'/(s+'.py')).stat().st_size for s in group),list(group))for n in range(len(valid)+1)for group in combinations(valid,n) if union(group,credit)==results['all']['faults'])
    return dict(viable=viable,coverage=credit,portfolios=results,minimum=list(best))
if __name__=='__main__':
    x=compute();save(base/'results.json',x)
    print(x['coverage'],x['minimum'])
    for k,r in x['portfolios'].items():print(k,r['score'],len(r['faults']),len(r['without_file_cap']),r['raw'],r['net'],r['size'],list(r['requests'].values()))
