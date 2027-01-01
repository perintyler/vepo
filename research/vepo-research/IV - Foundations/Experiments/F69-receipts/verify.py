from receipts import ordered,teams,schedule,Band
from collections import Counter
from functools import cache
from random import Random
from itertools import product

rng=Random(69)
stats=Counter()
def job(n):
    sign=rng.choice([-1,1])
    full=(1<<n)-1
    first=rng.randrange(-3,4)
    single=[rng.randrange(-3,4) for i in range(n)]
    effect=sign*rng.choice([0,1,4,8,100])
    @cache
    def truth(mask):
        base=first+sum(x for i,x in enumerate(single) if mask>>i&1)
        return base+(effect if mask==full else 0 if mask.bit_count()<2 else rng.randrange(-8,9))
    @cache
    def band(mask):
        t=truth(mask)
        return Band(t-rng.randrange(3),t+rng.randrange(3))
    widths=[band((1<<i)-1).hi-band((1<<i)-1).lo for i in range(2,n)]
    r=rng.randrange(1,6)
    for mode in range(3):
        f=truth if not mode else band
        def read(batch):return tuple(map(f,batch))
        init=(f(0),[f(1<<i) for i in range(n)],f(full),read)
        if mode==2:
            out=teams(*init,rng.randrange,trials=18)
            assert len(out.batches)<=1
        else:
            out=ordered(*init,waves=r,widths=widths if mode else [0]*(n-2))
            assert len(out.batches)<=r
            assert sum(map(len,out.batches))<=sum(schedule(n,r))
            if out.slack>0:
                assert out.witness
                stats["promised"]+=1
            if not mode and effect:assert out.witness
        seen=dict(out.readings)
        assert len(seen)==len(out.readings)==n+2+sum(map(len,out.batches))
        stats["calls"]+=len(seen)-n-2
        if out.witness:
            w=out.witness
            p,q=w.left,w.right
            assert not p&q and p and q
            if mode!=2:assert p==q-1 and q.bit_count()==1
            actual=truth(p|q)-truth(p)-truth(q)+truth(0)
            assert w.effect.lo<=actual<=w.effect.hi and (w.effect.lo>0 or w.effect.hi<0)
            assert all(x in seen for x in (p,q,p|q,0))
            stats[mode]+=1
for _ in range(300):job(rng.randrange(2,13))
print(stats)
@cache
def cap(r,b):
    if r==0:return 1
    return max((1+i)*cap(r-1,b-i) for i in range(b+1))
for n in range(2,33):
    for r in range(1,9):
        b=sum(schedule(n,r))
        assert cap(r,b)>=n-1 and (not b or cap(r,b-1)<n-1)
def tight(n,s):
    if s==n:return Band(n-2,n-2)
    if s<2:return Band(0,0)
    return Band(s-2,s-1)
count=0
for n in range(2,9):
    for choices in product(range(3),repeat=n):
        a,b=choices.count(1),choices.count(2)
        if a and b:
            i,j,k=[tight(n,t) for t in (a,b,a+b)]
            assert k.lo<=i.hi+j.hi and k.hi>=i.lo+j.lo
            count+=1
print("tight",count,"schedules",31*8)
