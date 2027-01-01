from collections import Counter
from itertools import accumulate,permutations
from operator import or_
from products import bits
from random import Random
from release151 import release
def charge(w,key,n,limit=40000000):
    w[key]+=n
    if w[key]>limit:raise OverflowError(key)
def score(x,A,B):
    return sum(v for m,v in A if x&m)-sum(v for m,v in B if not m&~x)
def total(seq,A,B):
    return sum(score(x,A,B) for x in accumulate(seq,or_))
def event(domain,A,B,w):
    m=len(A)+len(B)
    if m>14:raise OverflowError('events')
    assert all(k and not k&~domain and v>0 for k,v in A+B)
    q=1<<m
    charge(w,'ideals',q)
    weight=[0]*q
    free=[0]*q
    valid=[True]*q
    arcs=[(1<<(j+len(A)),sum(1<<i for i,(x,u) in enumerate(A) if x&y)) for j,(y,v) in enumerate(B)]
    for s in range(q):
        if any(s&b and a&~s for b,a in arcs):
            valid[s]=False
            continue
        z=domain
        for i,(x,u) in enumerate(A):
            if s>>i&1:weight[s]+=u
            else:z&=~x
        for j,(x,u) in enumerate(B,len(A)):
            if s>>j&1:
                weight[s]-=u
                z&=~x
        free[s]=z
    free.extend([0,0])
    memo={}
    def dp(s,t):
        if (s,t) in memo:return memo[s,t][0]
        charge(w,'states',1,1000000)
        lo=max(s,0)
        span=min(t,q-1)^lo
        skip=free[s]|free[t]
        best=None
        k=span
        while True:
            j=lo|k
            charge(w,'splits',1)
            if j!=s and j!=t and valid[j]:
                cost=dp(s,j)+dp(j,t)+weight[j]*(free[j]&~skip).bit_count()
                if best is None or cost<best[0]:best=cost,j
            if not k:break
            k=(k-1)&span
        if best is None:
            assert (s==-1 and not t) or (t==q and s==q-1) or (0<=s<t<q and span.bit_count()==1)
            best=0,None
        memo[s,t]=best
        return best[0]
    def decode(s,t):
        j=memo[s,t][1]
        if j is not None:
            yield from decode(s,j)
            yield from bits(free[j]&~(free[s]|free[t]))
            yield from decode(j,t)
    try:
        optimum=dp(-1,q)-sum(v for k,v in B)
        seq=list(decode(-1,q))
        assert sorted(seq)==list(bits(domain))
        assert total(seq,A,B)==optimum
        return optimum,seq
    finally:memo.clear()

def test():
    rng=Random(15201)
    w=Counter()
    for n in range(1,9):
        domain=(1<<n)-1
        for _ in range(12 if n<8 else 3):
            rows=[[(rng.randint(1,domain),rng.randint(1,6)) for _ in range(rng.randint(0,4))] for _ in range(2)]
            A,B=rows
            v,r=event(domain,A,B,w)
            c=[score(x,A,B) for x in range(domain+1)]
            assert v==min(sum(c[x] for x in accumulate(p,or_)) for p in permutations(bits(domain)))
            a=[0]
            for x in range(1,domain+1):a.append(c[x]+min(a[x^j] for j in bits(x)))
            assert v==a[-1]
            assert event(domain,A,[],w)[0]==release(A,domain)
            w['tested']+=1
    print(w)
    assert event(7,[(1,1)],[(2,1)],w)[0]==-2
    for n in [40,151,1000]:
        w=Counter()
        x=(1<<n)-1
        masks=[rng.getrandbits(n) for _ in range(12)]
        # Distinct paired terms, including asymmetric read sets.
        A=[(masks[i]|(1<<i),v) for i,v in enumerate([4,2,7,3,5,6])]
        B=[(masks[i+6]|(1<<i),v) for i,v in enumerate([4,2,7,3,5,6])]
        print(n,event(x,A,B,w)[0],w)
if __name__=='__main__':test()
