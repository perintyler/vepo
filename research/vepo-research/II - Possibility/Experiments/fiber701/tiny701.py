from fiber701 import Fiber, PriceAtlas, add
from collections import defaultdict
from math import comb
def exhaust(sizes):
    items=[(j//3,None,s) for j,s in enumerate(sizes)]
    families=[{((0,b,0),frozenset([i])),((1,b-1,0),frozenset([i+5]))} for i,b in enumerate([1,1,3,8])]
    w=[1,3,2,1]
    p=PriceAtlas(items,families)
    f=Fiber(p,w,3)
    by=defaultdict(set)
    for m in range(1<<len(items)):
        ids=[j for j in range(len(items)) if m>>j&1]
        shift=(len({items[j][0] for j in ids}),sum(sizes[j] for j in ids),len(ids))
        for k,fam in enumerate(families):
            costs=frozenset(add(c,shift) for c,d in fam)
            for alias in range(w[k]):
                for idle in range(3):by[costs].add((4*m+k,alias,idle))
    assert len(by)==p.count
    for costs,group in by.items():
        assert len(group)==f.count(costs)
        seen=set()
        for j in range(len(group)):
            v=f.select(costs,j)
            assert f.rank(costs,*v)==j
            seen.add(v)
        assert seen==group
    print('exact',sizes,len(by),sum(map(len,by.values())),dict(f.work))
for sizes in [[],[1]*9,[1<<i for i in range(9)],[1,3,2,7,7,2,3,4,3,1]]:
    exhaust(sizes)
one=[{((0,0,0),frozenset())}]
p=PriceAtlas([(j,None,1) for j in range(34)],one)
f=Fiber(p,[1])
assert f.count({(17,17,17)})==comb(34,17)
print('balanced',p.count,comb(34,17),dict(f.work))
try:PriceAtlas([(j,None,1<<j) for j in range(34)],one)
except OverflowError as e:print('abstain',e)
else:raise AssertionError
try:Fiber(PriceAtlas([(0,None,32000000)],one),[1])
except OverflowError as e:print('coefficient abstain',e)
else:print('single high byte admitted')
