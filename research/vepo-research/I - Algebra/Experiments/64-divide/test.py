from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod
from trace_product import factor_counts,histogram

def f(x,c,d):
    m=c//d
    if d==1:
        return prod(j-x for j in range(m+1))
    return prod((x-j)**2 for j in range(m)) * (m-x)**(1 if c%d==0 else 2)

def trial(S,Q,stats):
    cap=max(S.values())
    t=min(Q,key=lambda w:(len(w),w))
    d=Q[t]
    H={x[:len(x)-len(t)]:v for x,v in Q.items()
       if len(x)>len(t) and x[len(x)-len(t):]==t}
    R={}
    bound=max(map(len,S))+max(map(len,Q))
    bad=None
    for n in range(bound+1):
        total=0
        for w in product((0,1),repeat=n):
            k=S.get(w+t,0)
            for y,j in H.items():
                if w[-len(y):]==y:
                    k-=j*R.get(w[:-len(y)],0)
            if k:
                x=Fraction(k,d)
                R[w]=x
                total+=f(x,cap,d)
                if x<0 or x.denominator!=1 or x>cap//d:
                    bad=x
                stats['nonzero']+=1
            stats['words']+=1
        if bad is not None:
            assert total>0,(S,Q,n,total)
            break
        assert not total
    if bad is not None:
        stats['fraction' if bad.denominator>1 else 'negative']+=1
        feasible=False
    else:
        Y=Counter()
        for w,k in R.items():
            for v,r in Q.items():
                Y[w+v]+=k*r
        feasible=Y==S
        stats['yes' if feasible else 'mismatch']+=1
    answer=factor_counts(S,histogram(Q))
    assert feasible==(answer is not None and answer[1]==Q),(S,Q,answer,R)
    stats['tests']+=1
    assert stats['tests']<=100000 and stats['words']<=5000000
words=[w for n in range(3) for w in product((0,1),repeat=n)]
qs=['- 0','0 10','0 1','- - 0','0 0 1','1 01 11','0 1 00 11','- - - 0 1','0','- -']
stats=Counter()
for counts in product(range(3),repeat=len(words)):
    S={w:k for w,k in zip(words,counts) if k}
    if S:
        for q in qs:
            Q=Counter(tuple(map(int,w.replace('-',''))) for w in q.split())
            trial(S,Q,stats)
print(stats)
