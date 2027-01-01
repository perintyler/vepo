from itertools import combinations,product
from math import comb
ops=0
def step(n=1):
    global ops
    assert ops+n<=160000
    ops+=n
def order(w):
    d=(w-1).bit_length()
    ones=(1<<d)-1
    patterns={0,ones}
    for j in range((d-1).bit_length()):
        p=sum(1<<i for i in range(d) if i>>j&1)
        patterns.update([p,ones^p])
    for z in patterns:
        yield sorted(range(w),key=lambda i:i^z)
for w in range(3,31):
    positions=[{x:i for i,x in enumerate(pi)} for pi in order(w)]
    for t in combinations(range(w),3):
        step()
        assert {min(t,key=r.get) for r in positions}==set(t)=={max(t,key=r.get) for r in positions}
print('triple permutations',ops)
for m in range(3,10):
    for j in range(1,4):
        masks=[sum(1<<i for i in S) for S in combinations(range(m),j)]
        # An antichain group G_S is omitted only if selected upper elements are in S.
        for mask in masks:
            step(2**m)
            possible=[a for a in range(1<<m) if a&mask==mask and not a&~mask]
            assert possible==[mask]
        # For h replicas in each group, every pair needs opposite values in this slice.
        for h in (2,3,5,17):
            patterns=[tuple(1-(u>>i&1) for i in range((h-1).bit_length())) for u in range(h)]
            step(h)
            assert len(set(patterns))==h
print('forced projections',ops)
for d in range(1,4000):
    step()
    t=max(1,(d.bit_length()-1)//2)
    # number of row blocks times worst sum of side sizes
    assert ((d+t-1)//t)*(d+t*(1<<t))<=20*d*d/d.bit_length()
print('rectangle estimate',ops)
