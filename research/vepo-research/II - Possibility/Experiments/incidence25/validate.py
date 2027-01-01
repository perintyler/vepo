from functools import lru_cache
from itertools import combinations,chain
from random import Random
from collections import Counter

def bitset(xs):
    return sum(1<<i for i in xs)

def subsets(x):
    while x:
        v=x&-x
        x-=v
        yield v

states=worlds=cases=0
INF=10**6

def optimum(f,n,depth):
    global states
    allp=(1<<n)-1
    masks=[bitset(i for i,x in enumerate(f) if x&q) for q in range(1<<n)]
    @lru_cache(None)
    def rec(live,got,b):
        global states
        if states>=1000000: raise OverflowError
        states+=1
        if not live: return 0
        if not live&(live-1) and got|f[live.bit_length()-1]==allp: return 0
        if not b or live.bit_count()>1<<b: return INF
        best=INF
        for q in range(1,1<<n):
            a=rec(live&masks[q],got,b-1)
            if a>=best: continue
            c=rec(live&~masks[q],got|q,b-1)
            best=min(best,q.bit_count()+max(a,c))
        return best
    return rec((1<<len(f))-1,0,depth)

def fixed(f,n):
    # Distinct loss sets are identified by acquiring exactly their complements.
    required=bitset(n*i+j for i,x in enumerate(f) for j in range(n) if not x>>j&1)
    cover=[sum(q<<(n*i) for i,x in enumerate(f) if not x&q) for q in range(1,1<<n)]
    for d in range(1,4):
        best=INF
        for qs in combinations(range(len(cover)),d):
            done=0
            for q in qs: done|=cover[q]
            if done==required: best=min(best,sum((q+1).bit_count() for q in qs))
        if best<INF: return d,best
    return 4,INF

def split(f,n):
    target=len(f)//2
    supports=[(bitset(i for i,x in enumerate(f) if x>>k&1),1<<k) for k in range(n)]
    witness={0:0}
    # Independent small search for a prefix-union witness.
    for s,q in supports:
        assert s.bit_count()<=2
        if s:
            for prev,p in list(witness.items()):
                if (prev|s).bit_count()<=target:
                    witness.setdefault(prev|s,p|q)
                    if (prev|s).bit_count()==target: return p|q
    assert len(f)==3
    return next(q for s,q in supports if s.bit_count()==2)

def strategy(f,n,sharp):
    global worlds
    full=(1<<n)-1
    depth=volume=0
    def descend(f,got,d,v,sharp):
        nonlocal depth,volume
        global worlds
        if len(f)==1:
            q=full&~f[0]&~got
            depth=max(depth,d+bool(q))
            volume=max(volume,v+q.bit_count())
            worlds+=1
            assert worlds<=2000000
            return
        m=len(f)-1
        refine=sharp and 0 in f and m>=2 and not m&(m-1)
        if refine and m==2:
            a,b=sorted((x for x in f if x),key=int.bit_count,reverse=True)
            assert a&~b
            q=full&~b&~got
            assert q&a
            # On success, one final query of B covers absence or finishes B on erasure.
            assert (got|q|b)==full
            worlds+=2
            depth=max(depth,d+2)
            volume=max(volume,v+q.bit_count()+b.bit_count())
            descend([a],got,d+1,v+q.bit_count(),False)
            return
        q=split(f,n)
        hit=[x for x in f if q&x]
        miss=[x for x in f if not q&x]
        assert abs(len(hit)-len(miss))<=1 and q.bit_count()<=min(len(hit),len(miss))
        descend(hit,got,d+1,v+q.bit_count(),False)
        descend(miss,got|q,d+1,v+q.bit_count(),refine)
    descend(f,0,0,0,sharp)
    return depth,volume

def check(f,n,exact=False):
    global cases
    cases+=1
    assert cases<=500000
    m=len(f)-1
    d,v=strategy(f,n,False)
    h,w=strategy(f,n,True)
    assert d<=m.bit_length()+1 and v<=n+m
    assert h<=max(2,1+(m-1).bit_length())
    if exact:
        optimum3=optimum(f,n,3)
        lo,vol=fixed(f,n)
        if h<=3 or lo<=3: assert optimum3<=min(n+m if d<=3 else INF,w if h<=3 else INF,vol)
        if m==2:
            a,b=f[1:]
            if a&b and a&~b and b&~a:
                c=(a&b).bit_count()
                outside=n-(a|b).bit_count()
                assert (lo,vol)==(3,n+outside)
                assert optimum(f,n,2)==n+max(0,outside-c)
                assert optimum3==n
    return h,w

def families():
    for n in range(1,5):
        for family in range(1,1<<((1<<n)-1)):
            f=[0]+[x for x in range(1,1<<n) if family>>(x-1)&1]
            if all(sum(x>>k&1 for x in f)<=2 for k in range(n)):
                check(f,n,True)
    print('all through four',cases,worlds,states)
    for m in range(1,6):
        links=[(i,j) for i in range(m) for j in range(i,m)]
        for mask in range(1,1<<len(links)):
            paths=[e for k,e in enumerate(links) if mask>>k&1]
            f=[0]+[bitset(k for k,e in enumerate(paths) if i in e) for i in range(m)]
            if len(set(f))==m+1: check(f,len(paths))
    print('with graphs',cases,worlds,states)

def extra():
    count=0
    for n in range(3,7):
        for a in range(1,n):
            for b in range(1,n-a):
                for c in range(1,n-a-b+1):
                    x=(1<<(a+c))-1
                    y=((1<<(b+c))-1)<<a
                    f=[0,x,y]
                    assert optimum(f,n,2)==n+max(0,n-a-b-2*c)
                    assert optimum(f,n,3)==n
                    count+=1
    print('crossing sizes',count,states)
    rng=Random(183)
    for _ in range(100):
        n=10
        paths=[set(rng.sample(range(8),rng.randrange(1,3))) for j in range(n)]
        f=sorted(set([0]+[bitset(k for k,e in enumerate(paths) if i in e) for i in range(8)]))
        check(f,n)
    lines=[{i,(i+1)%7,(i+3)%7} for i in range(7)]
    f=[0]+[bitset(k for k,e in enumerate(lines) if i in e) for i in range(7)]
    print('Fano split',sorted(set(sum(bool(q&x) for x in f) for q in range(128))))
    assert optimum(f,7,3)==INF
    print('Fano depth four volume',optimum(f,7,4))
    print('final',cases,worlds,states)
if __name__=='__main__':
    families()
    extra()
