from source import TIP,scripts,target,paths
from git_replay import Index
from guards import Leaf,prefixes
from subsidy import Subsidy,waves
from cushion import compile_forest,verify
from collections import Counter
def nodes(f):
    for x in f:
        yield x
        yield from nodes(x.children)
forest=compile_forest(paths)
plan=Subsidy.compile(scripts)
above=sorted({k for p in paths for k in prefixes(p)})
x=Leaf(0o120000,b'new')
w=sum(t.worst for t in forest)
e=len(forest)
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
    if keys==dense:assert cost==w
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
print('rows',[(t.rule,t.worst,t.empty) for t in forest])
for h in range(10):
    test=index([])
    good,trace=plan.validate(test,h)
    assert good and sum(test.work.values())==e and trace==waves(plan.rows,h)
    high=index(dense)
    assert plan.validate(high,h)[0]
    print('budget',h,'batch sizes',list(map(len,trace)),'dense',sum(high.work.values()))
    assert sum(high.work.values())<=w+h
for k in range(100):
    data=dense[k%7::1+k%15]
    i=index(data)
    good,trace=plan.validate(i,k%10)
    assert good and sum(i.work.values())<=w+k%10
