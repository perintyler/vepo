from itertools import product,permutations
from collections import Counter
from random import Random
from support import _cyclic_masks,support_bound
from once import _emit
from lift import lift,plan
rng=Random(850)
C=Counter()
def subseq(w,perm):
    it=iter(w)
    return all(x in it for x in perm)
def verify(w,k):
    bits=_cyclic_masks(w,k)
    for m,ok in enumerate(bits):
        names=[i for i in range(k) if m>>i&1]
        direct=all(subseq(w[j:]+w[:j],p) for p in permutations(names) for j in range(len(w)))
        assert direct==ok,(w,m,direct,ok)
        C['masks']+=1
    C['words']+=1
for n in range(1,8):
    for w in product(range(3),repeat=n):verify(w,3)
for j in range(500):
    k=rng.randint(4,6)
    verify(rng.choices(range(k),k=rng.randint(1,25)),k)
print(C,flush=True)
def check(p,q,k):
    h=support_bound(p,q,work=C)
    coarse=support_bound(p,q,max_pairs=0,max_states=0)
    medium=support_bound(p,q,max_states=0)
    assert h<=medium<=coarse<=k
    table=[_emit(p,s)!=_emit(q,s) for s in [{i for i in range(k) if m>>i&1} for m in range(1<<k)]]
    C.update(cases=1,equal=not any(table),h=h,medium=medium,coarse=coarse)
    if not any(table):return
    assert sum(table)>=1<<(k-h)
    # Enumerate each face independently.
    for free in range(1<<k):
        if free.bit_count()<=h:continue
        counts=Counter(j & ~free for j,t in enumerate(table) if t)
        assert 1 not in counts.values(),(p,q,k,h,table,free)
    C['sharp']+=sum(table)==1<<(k-h)
S=[('a',),('b',)]+[(i,*(('',x) if b else (x,''))) for i in range(2) for x in 'ab' for b in range(2)]
plans=[p for n in range(3) for p in product(S,repeat=n)]
for p,q in product(plans,repeat=2):check(p,q,2)
for _ in range(12000):
    k=rng.randint(1,5)
    def rand():
        return [(rng.randrange(k),*rng.choices(['','a','b','aa','ab'],k=2)) for j in range(rng.randint(1,10))]
    p=rand()
    q=rand() if rng.randrange(2) else rng.sample(p,len(p))
    check(p,q,k)
print(C,flush=True)
for k in range(2,9):
    a,b=lift(k)
    p,q=list(plan(a)),list(plan(b))
    h=support_bound(p,q)
    print(k,h)
    assert h==k
