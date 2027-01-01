from source import TIP,scripts,target,paths
from git_replay import Index
from guards import Leaf,prefixes
from twowave import TwoWave
from cushion import compile_forest,verify
from collections import Counter
def nodes(f):
    for x in f:
        yield x
        yield from nodes(x.children)
forest=compile_forest(paths)
plan=TwoWave.compile(scripts)
above=sorted({k for p in paths for k in prefixes(p)})
x=Leaf(0o120000,b'new')
w=sum(t.worst for t in forest)
w,e=plan.front[0].worst,plan.front[0].empty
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
for j,policy in enumerate(plan.front):
    empty=index([])
    heavy=index(dense)
    ok,a=plan.validate(empty,j)
    success,b=plan.validate(heavy,j)
    assert ok and success and sum(a)==policy.empty and sum(b)<=policy.worst
    print('front',policy.worst,policy.empty,len(policy.cuts),a,b)
