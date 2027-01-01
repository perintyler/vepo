from fractions import Fraction as F
from math import ceil,comb,log,exp,sqrt
from collections import Counter
from itertools import product
import sys

cost=Counter()
def reserve(label,n):
    if n<0 or sum(cost.values())+n>300000:raise RuntimeError('prior cap')
    cost[label]+=n

def leaf(w,x):
    # m address bits always read. Last bit is queried at a marked address only.
    a=x//2
    return (a,x%2 if (w>>a)&1 else None)

def direct():
    runs=0
    for N,B in [(2,4),(4,2)]:
        T=2*N
        for w in range(1<<N):
            k=w.bit_count()
            reserve('table vectors',T)
            table=[leaf(w,x) for x in range(T)]
            sizes=Counter(table)
            assert sorted(sizes.values())==[1]*(2*k)+[2]*(N-k)
            for b in range(B+1):
                reserve('history reads',T**(b+1)*(b+1))
                unseen=0
                old=0
                for draws in product(range(T),repeat=b+1):
                    seen={table[i] for i in draws[:-1]}
                    old+=len(seen)
                    unseen+=table[draws[-1]] not in seen
                a=F(T-2,T)**b
                h=F(T-1,T)**b
                assert F(unseen,T**(b+1))==a+(h-a)*F(k,N)
                assert F(old,T**(b+1))==(N-k)*(1-a)+2*k*(1-h)
                runs+=1
    print('moments',runs)

def histories():
    # Adaptive permutation probes. Every binary response string receives
    # its exact probability under every fixed marking size.
    N=8
    for q in range(1,5):
        hist=Counter()
        reserve('adaptive transcripts',q*(1<<N))
        for w in range(1<<N):
            used=set()
            t=0
            for i in range(q):
                a=(3*t+i)%N
                while a in used:a=(a+1)%N
                used.add(a)
                value=leaf(w,2*a+(t%2))
                t=t*2+int(value[1] is not None)
            hist[w.bit_count(),t]+=1
        reserve('hypergeom',(N+1)*(1<<q))
        for (k,t) in product(range(N+1),range(1<<q)):
            r=k-t.bit_count()
            assert hist[k,t]==(comb(N-q,r) if 0<=r<=N-q else 0)
        for p in [F(1,8),F(1,2),F(3,4)]:
            reserve('mixtures',(N+1)*(1<<q))
            for t in range(1<<q):
                assert sum(hist[k,t]*p**k*(1-p)**(N-k) for k in range(N+1))==p**t.bit_count()*(1-p)**(q-t.bit_count())
    print('conditional transcripts verified',N)

def score():
    # Exact rational variance, trigger and tail checks for all singleton fractions.
    runs=free=exact=0
    worst=F()
    for N in [2,4,8,16,32,64]:
        T=2*N
        for b in [0,1,N,2*N,4*N,8*N]:
            R=F(T-1,T-2)**b
            U=R-1
            for e in [F(1,4),F(1,8)]:
                Q=U**2/(R*e**2)
                q=0 if (1-e)*R<=1+e else min(T,ceil(Q))
                free+=q==0
                exact+=q==T
                reserve('score states',(N+1)*(q+1))
                for k in range(N+1):
                    p=F(k,N)
                    mu=1+p*U
                    assert 4*R*p*(1-p)*U**2<=mu**2*U**2
                    if not q:
                        assert (1-e)*mu<=1+e<=(1+e)*mu
                    elif q<T:
                        # The successful interval can be computed before summing tails.
                        lo=(mu*(1-e)-1)*q/U
                        hi=(mu*(1+e)-1)*q/U
                        bad=F(sum(comb(q,i)*k**i*(N-k)**(q-i) for i in range(q+1) if not lo<=i<=hi),N**q)
                        assert bad<=F(1,4)
                        worst=max(bad,worst)
                    runs+=1
    print('score rows',runs,'free settings',free,'full settings',exact,'max failure',float(worst))

def priors():
    from math import log1p
    arms=Counter()
    for i,j,k in product(range(12,31),range(1,11),range(2,13)):
        reserve('prior states',1)
        N=2**i
        b=j*N
        R=exp(b*log1p(1/(2*N-2)))
        U=R-1
        eps=2**(-k)
        if eps/U>=1/32:continue
        p=1/(4*R)
        terms=[8*eps/U,32*sqrt(p/N),1024/N]
        h=max(terms)
        arms[terms.index(h)]+=1
        Q=U**2/(R*eps**2)
        assert p+h<=.5
        assert (.75-eps)*U*h>2*eps*(1+p*U)
        assert 64*(p+h)/(N*h*h)<=.125+1e-12
        kl=p*log(p/(p+h))+(1-p)*log((1-p)/(1-p-h))
        assert kl<=2*h*h/(p+h)+1e-13<=2048/min(N,Q)+2e-13
    print('priors by controlling term',dict(arms))

def late():
    from math import log1p
    for N in (16,256,4096,65536):
        reserve('late settings',1)
        T=2*N
        b=ceil(T*log(N))
        a=exp(b*log1p(-2/T))
        h=exp(b*log1p(-1/T))
        R=h/a
        marginal=(h-a)/N+a
        d0=N*(1-a)
        d1=(N-1)*(1-a)+2*(1-h)
        print('rare',N,b,'base',a,'split',marginal,'ratio',marginal/a,'total ratio',d1/d0)
        assert marginal/a>5/3 and d1/d0<1+2/N and R>=N

print(sys.version)
direct()
histories()
score()
priors()
late()
print('charges',dict(cost),sum(cost.values()))

