from itertools import combinations
from math import comb,isqrt
from random import Random
from round_plan import _levels,_profile,_batches
rng=Random(353)
def cases():
    for n in range(5,12):
        for P in range(1,n):
            if (n-1)%P or (n-1)//P<2:continue
            for kind in range(3):
                for dummy in combinations(range(n),P):
                    yield n,P,kind,dummy
def units(n,P):
    return n*(comb(n,2)+comb(n,3))*isqrt((n-1)//P-1)
def test(n,P,kind,dummy):
    slots=(n-1)//P-1
    q=isqrt(slots)
    real=[v for v in range(n) if v not in dummy]
    m=len(real)
    # Parent indices increase in original label only when moving away from root.
    def ancestor(v):
        return (v-1,0,(v-1)//2)[kind]
    p=[None]+[real.index(ancestor(v)) if ancestor(v) in real else 0 for v in real[1:]]
    _,d,_=_levels(p)
    chosen=rng.sample(range(1,m),q*P)
    for off in range(q):
        new=[None]+[0 if d[i]%q==off or i in chosen else p[i] for i in range(1,m)]
        _,depth,left=_levels(new)
        rounds,_=_profile(depth,P)
        groups=tuple(_batches(new,depth,left,P))
        assert len(groups)==rounds==slots and all(len(g)==P for g in groups)
        for active in (2,3):
            for X in combinations(range(n),active):
                seen=set()
                omit=0
                for g in groups:
                    batch={real[0 if i==omit else i] for i in g}
                    assert len(batch)==P and not batch&seen
                    hits=batch.intersection(X)
                    if len(hits)==1 and not seen.intersection(X):
                        omit=new[real.index(next(iter(hits)))]
                    seen.update(batch)
                last=set(dummy)
                if len(seen.intersection(X))>=2:
                    last.remove(dummy[0])
                    last.add(real[omit])
                assert len(last)==P and not seen&last
                seen.update(last)
                if set(X).intersection(dummy):continue
                uncertain=len(seen.intersection(X))==2
                if active==3:assert not uncertain
                else:
                    x,y=map(real.index,X)
                    assert uncertain==(new[y]!=x)
                    if X[0]==ancestor(X[1]) and y not in chosen and d[y]%q!=off:
                        assert not uncertain
count=used=0
for case in cases():
    cost=units(*case[:2])
    if used+cost>800000:
        print("stop before",case)
        break
    used+=cost
    test(*case)
    count+=1
print(count,"units",used)

