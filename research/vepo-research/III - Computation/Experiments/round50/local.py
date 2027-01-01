from itertools import product,combinations
from collections import Counter
from functools import lru_cache
left=95000
def pay(n=1):
    global left
    if left<n:raise RuntimeError('cap')
    left-=n
# Every vertex later than three and having three color-3 neighbors.
for n in [3,4]:
    edges=list(combinations(range(n),2))
    ok=[]
    for vals in product([1,2],repeat=len(edges)):
        pay(1+len(vals))
        v=dict(zip(edges,vals))
        if any(sum(v[p]==1 for p in edges if i in p)>1 for i in range(n)):continue
        triples=[]
        for group in combinations(range(n),3):
            pay(1)
            z=[v[p] for p in combinations(group,2)]
            assert z.count(2)>=2
            # All triple points are forced 1. No adjacent pair can be 1.
            if 1 in z:break
            triples.append(set(group))
        else:
            if not any(len(a^b)==2 for a,b in combinations(triples,2)):ok.append(vals)
    assert ok==([(2,2,2)] if n==3 else [])
    print('compatible group',n,ok)
# d=6, color four. a=0, B=1,2, C=3,4,5.
colors={0:4,1:1,2:2,4:2,8:3,16:3,32:3}
C=(8,16,32)
for i,j in combinations(C,2):colors[i|j]=2
def nbr(v):
    return {v^(1<<i) for i in range(6)}
def setcolor(v,s):
    pay()
    assert colors.setdefault(v,s)==s
for c in C:
    pay(10)
    available={1,2,3,4}-{colors.get(i) for i in nbr(c|1)}
    assert sum(colors.get(i)==2 for i in nbr(c))==2
    available.discard(2)
    assert available=={4}
    setcolor(c|1,4)
    for i in nbr(c):
        if colors.get(i)==2:setcolor(i^1,3)
    assert sum(colors.get(i)==3 for i in nbr(c|1))==3
    assert sum(colors.get(i)==1 for i in nbr(c|1))==1
    for i in nbr(c|1):
        if i not in colors:setcolor(i,2)
for b in (2,4):
    hist=Counter(colors.get(i) for i in nbr(1|b))
    assert hist[1] and hist[2]>=3
    print('contradiction',1|b,hist)
# Two rounds. Query set s then all uncovered. For each s, find worst tiling.
for d in [2,3]:
    N=1<<d
    faces=[]
    for bits in product([0,1,2],repeat=d):
        pay(N)
        if bits.count(2)<=2:
            faces.append(sum(1<<j for j in range(N) if all(a==2 or (j>>i)&1==a for i,a in enumerate(bits))))
    results=Counter()
    for s in range(1<<N):
        costs={f:((s&f).bit_count() or f.bit_count())-1 for f in faces}
        pay(len(costs))
        @lru_cache(None)
        def worst(rest):
            pay()
            if rest==0:return 0
            best=0
            for f in faces:
                if f&(rest&-rest) and f&rest==f:
                    pay()
                    best=max(best,costs[f]+worst(rest^f))
            return best
        results[worst((1<<N)-1)]+=1
    assert min(results)==N//4
    print('duplicate budget',d,sorted(results.items()))
print('charged',95000-left)

