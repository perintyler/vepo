from collections import Counter
from functools import cache
from fractions import Fraction as F
from math import comb,log,sqrt,floor
from itertools import product
if not __debug__:raise RuntimeError
ev=Counter(reserve=7000)
def tick(key,n=1):
    if ev.total()+n>190000:raise RuntimeError(ev)
    ev[key]+=n

@cache
def shapes(n):
    if n==1:return (1,)
    return tuple((a,b) for i in range(1,n//2+1)
                 for a in shapes(i) for b in shapes(n-i)
                 if 2*i!=n or str(a)<=str(b))

@cache
def outcomes(T):
    if type(T) is int:return [(F(1),0,T*T)],T
    left,n=outcomes(T[0])
    right,m=outcomes(T[1])
    out=[]
    for (p,a,x),(q,b,y) in product(left,right):
        tick("marks",2)
        out.append((p*q*n/(n+m),max(a,b+1),x+3*y))
        out.append((p*q*m/(n+m),max(a+1,b),3*x+y))
    return out,n+m

for n in range(1,10):
    best=0
    for T in shapes(n):
        hist,total=outcomes(T)
        assert total==n and sum(p for p,d,e in hist)==1
        assert sum(p*e for p,d,e in hist)==n*n
        best=max(best,1+sum(p*d for p,d,e in hist))
    print("shape",n,len(shapes(n)),best,flush=True)
for T in (((2,3),7),(5,((1,3),(7,8)))):
    hist,total=outcomes(T)
    assert sum(p*e for p,d,e in hist)==total**2

# Terminal pair path. Direct first-hit rank recurrence vs independent Bernoulli.
G={2:[F(1)]}
for n in range(3,41):
    p=[F(2,n)]+[F(0)]*(n-2)
    for j in range(2,n):
        for i,u in enumerate(G[j]):
            p[i+1]+=u/n
            tick("rank")
    alt=[F(0)]*(n-1)
    for i,u in enumerate(G[n-1]):
        alt[i]+=u*(n-1)/n
        alt[i+1]+=u/n
    assert p==alt and sum(p)==1
    assert sum(u*3**i for i,u in enumerate(p))==F((n+1)*(n+2),12)
    G[n]=p

def exact(d,n):
    bins=Counter()
    for j in range(d+1):
        for i,u in enumerate(G[n]):
            bins[i+j]+=comb(d,j)*u
    for level,a in bins.items():
        tick("tilt")
        prob=F()
        cdf=F(1)
        for j in range(d+1):
            w=level-j
            cdf*=sum(G[n][:max(w,0)],F())**comb(d,j)
            if 0<=w<len(G[n]):
                prob+=F(comb(d,j)*3**j,4**d)*G[n][w]*3**w*12/((n+1)*(n+2))
        assert prob*4**d*(n+1)*(n+2)==12*a*3**level
        assert float(cdf)<=__import__("math").exp(-float(a))+1e-12
for n in range(3,16):exact(5,n)

# Larger finite shape using the independent un-tilted tail probabilities.
def finite(d,n):
    p=[1.]
    for j in range(3,n+1):
        tick("convolution",len(p))
        p=[a*(1-1/j)+b/j for a,b in zip(p+[0.],[0.]+p)]
    for j in range(len(p)-2,-1,-1):p[j]+=p[j+1]
    def prob(u):
        from math import expm1,log1p
        if u<=d:return 1.
        return -expm1(sum(comb(d,j)*log1p(-p[u-j]) for j in range(d+1)
                          if u-j<len(p)))
    e=1+sum(prob(u) for u in range(1,n+d))
    m=n*2**d
    center=(2*log(m)-.5*log(log(m)))/log(3)
    print("pair waves",d,n,m,round(e,6),round(center,6))
for n in (8,32,128,384):
    d=round((3-2/log(3))*log(n)/(2*log(2)/log(3)-.75))
    finite(d,n)
print(ev,ev.total())

