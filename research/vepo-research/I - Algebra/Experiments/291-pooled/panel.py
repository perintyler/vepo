from source import TIP,scripts,target,paths
from git_replay import Index
from guards import Leaf,prefixes
from pooled import Pooled
from cushion import compile_forest,verify
from collections import Counter
def nodes(f):
    for x in f:
        yield x
        yield from nodes(x.children)
forest=compile_forest(paths)
plan=Pooled.compile(scripts)
above=sorted({k for p in paths for k in prefixes(p)})
x=Leaf(0o120000,b'new')
w=sum(t.worst for t in forest)
e=plan.frontier[0][1]
print(plan.frontier)
print(TIP,len(paths),len(above),w,e,sorted(Counter(t.rule for t in nodes(forest)).items()))
def index(keys):
    i=Index()
    for k in keys:i.change(k,x)
    i.work.clear()
    return i
dense=[p+s for p in above for s in (b'/_algebra1',b'/_algebra2')]
for keys in ([],dense,[dense[0]],[dense[-1]]):
    i=index(keys)
    assert plan.execute(i)
    gold=index(keys)
    for p,v in target.items():gold.change(p,v)
    assert gold.files==i.files and gold.counts==i.counts
    cost=i.work['shape']+i.work['value']
    assert cost<=w
    if not keys:assert cost==e
    if keys==dense:print("dense gap",w-cost)
    print('success',len(keys),cost,sum(i.work.values()),dict(i.work))
costs=[]
for p in sorted(paths)+above+[q+b'/sub' for q in sorted(paths)]:
    i=index([p])
    old=index([p])
    assert not plan.execute(i)
    assert i.files==old.files and i.counts==old.counts
    costs.append(sum(i.work.values()))
print('failure',len(costs),min(costs),max(costs))
assert max(costs)<=w
queries=[x.query for x in plan.parts if x.query]
odd=[p for p in dense if all(not p.startswith(q+b'/') for q in queries)]
late=[p for p in dense if any(p.startswith(q+b'/') for q,_ in plan.rest)]
for point,(bound,expected) in enumerate(plan.frontier):
    peak=0
    for k,keys in enumerate([[],dense,odd,late]+[dense[j%9::1+j%21] for j in range(160)]
                             +[[p] for p in dense]):
        i=index(keys)
        ok,trace=plan.validate(i,point)
        assert ok and sum(trace)==sum(i.work.values())<=bound and len(trace)<=3
        if not keys:assert sum(trace)==expected
        peak=max(peak,sum(trace))
        if k<4:print(point,k,trace,sum(trace))
    for p in sorted(paths)+above+[q+b'/sub' for q in sorted(paths)]:
        i=index([p])
        ok,trace=plan.validate(i,point)
        assert not ok and sum(trace)==sum(i.work.values())<=bound and len(trace)<=3
    print(point,'peak',peak)
    assert peak==bound
