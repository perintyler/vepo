from maximum import *
from random import Random
from itertools import product
import io,contextlib
rng=Random(3501)
vectors=points=pruned=maxonly=0
for case in range(100):
    n=rng.randrange(9)
    g=[rng.randrange(-5,6) for _ in range(n)]
    f=[(-i,j) for i in range(1,n+1) for j in range(1,n+1) if i!=j and rng.randrange(6)==0]
    off=rng.randrange(1<<n) if case%4==0 else 0
    t=rng.randrange(-4,12)
    def ok(x):
        return not x&off and all(not (x>>(-a-1)&1) or x>>(b-1)&1 for a,b in f)
    best=0
    profile={}
    for ternary in product(range(3),repeat=n):
        vectors+=1
        lo=sum(1<<i for i,v in enumerate(ternary) if v==2)
        hi=sum(1<<i for i,v in enumerate(ternary) if v)
        if not ok(lo) or not ok(hi): continue
        pos=[i for i,v in enumerate(ternary) if v==1]
        accepted=0
        for bits in product((0,1),repeat=len(pos)):
            points+=1
            if points>1000000 or vectors>300000: raise OverflowError
            x=lo|sum(1<<i for i,y in zip(pos,bits) if y)
            y=x^hi^lo
            if ok(x) and ok(y):
                accepted+=1
        k=accepted.bit_length()-1
        assert accepted==1<<k
        profile[k]=max(profile.get(k,-10**5),value(lo,g)+value(hi,g))
        costs=[value(z,g) for z in components(f,lo^hi)]
        vals=[value(lo,g)]
        for c in costs: vals+=[z+c for z in vals]
        best=max(best,sum(min(x,y)>=t for x,y in zip(vals,reversed(vals))))
    p,_=optimize(g,f,off)
    assert [x for x,h,l in p]==[profile[i] for i in range(len(profile))]
    for lb in sorted({0,best//2,max(0,best-1)}):
        b=Focus()
        b.price,b.slack=dual(p,t,lb.bit_length())
        if b.slack<0:
            assert best==lb
            continue
        core,isolates=focus(f,g,off,b)
        with contextlib.redirect_stdout(io.StringIO()):
            a,w=pick(core,isolates,t,lb,b)
        assert a==best
        pruned+=b.dropped
        if lb.bit_length()==len(p)-1 and best>lb:
            b=Width()
            core,isolates=focus(f,g,off,b)
            with contextlib.redirect_stdout(io.StringIO()):
                a,w=pick(core,isolates,t,lb,b)
            assert a==best
            maxonly+=1
print('systems',100,'vectors',vectors,'points',points,'trimmed',pruned,'width only',maxonly)
