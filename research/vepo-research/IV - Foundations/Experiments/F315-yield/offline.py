from fractions import Fraction as Q
from itertools import product,combinations
from math import prod
used=0
def reserve(c):
    global used
    assert used+c<=1500000
    used+=c
def probs(p):
    return [prod(t if x>>i&1 else 1-t for i,t in enumerate(p)) for x in range(1<<len(p))]
n=3
for ps in [(Q(1,2),)*3,(Q(1,8),Q(2,3),Q(7,8)),(Q(999,1000),)*3]:
    for a in (Q(0),Q(1,10),Q(1,2),Q(1)):
        xmass=probs(ps)
        umass=probs([p*a for p in ps])
        low=probs([p*(1-a*p) for p in ps])
        high=probs([p*(1+a*(1-p)) for p in ps])
        for g in range(1,128):
            reserve(8*8+8)
            E=[i for i in range(1,8) if g>>(i-1)&1]
            y=[int(any(x&e==e for e in E)) for x in range(8)]
            w=max(e.bit_count() for e in E)
            risk=sum(xmass[x]*umass[u] for x in range(8) for u in range(8) if y[x|u]!=y[x&~u])
            assert risk==sum(t*(b-c) for t,b,c in zip(y,high,low))
            assert risk<=1-(1-a)**w
            if g==64 and a==Q(1,2):print("AND",ps,float(risk),"bound",float(1-(1-a)**w))
def hist(m,w):
    if w==0:
        yield (m,)
    else:
        for i in range(m+1):
            for h in hist(m-i,w-1):
                yield h+(i,)
for w,m in ((2,4),(2,25),(3,8),(3,27),(4,16)):
    q=Q(1,round(m**(1/w)))
    assert q**w==Q(1,m)
    T=m*w*q
    best={}
    for h in hist(m,w):
        reserve(1)
        k=sum(j*r for j,r in enumerate(h))
        value=(1-q**w)**h[0]*(1-prod((1-q**(w-j))**h[j] for j in range(1,w+1)))
        assert value>=min(1,k*w/T)/8
        best[k]=min(best.get(k,1),value)
    assert len(best)==m*w+1
    print(w,m,"at one",float(best[1]),"at T/w",float(best[int(T/w)]))
print("units",used)

