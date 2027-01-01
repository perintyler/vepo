from collections import Counter
from math import comb,factorial,prod,exp,log,log1p
from fractions import Fraction as F
import sys

left=200000
def reserve(n):
    global left
    if n>left or n<0: raise RuntimeError('cap')
    left-=n

def exact(sizes):
    T=sum(sizes)
    live={0:1}
    peak=F()
    cases=0
    for b in range(1,3*T+1):
        reserve((3*len(sizes)+4)*len(live))
        nxt=Counter()
        for m,n in live.items():
            for j,s in enumerate(sizes):
                nxt[m | (1<<j)]+=n*s
        live=nxt
        assert sum(live.values())==T**b
        miss=[F(T-s,T)**b for s in sizes]
        g=[s*u for s,u in zip(sizes,miss)]
        target=sum(g)
        q=F(T-1,T)**b
        mean=var=fail=F()
        reserve((len(sizes)+2)*len(live))
        variance_bound=sum(x*x*z/(1-z) for x,z in zip(g,miss))
        for m,n in live.items():
            estimate=sum(x/(1-z) for j,(x,z) in enumerate(zip(g,miss)) if m>>j&1)
            mean+=n*estimate
            var+=n*(estimate-target)**2
            # Seen all implies switch to exact census.
            if m+1==1<<len(sizes):estimate=target
            if abs(estimate-target)>target/4:fail+=n
        assert mean==T**b*target and var<=T**b*variance_bound
        if b>=T:
            assert variance_bound<=2*q*q*target
            if target<=F(1,4):assert 4*fail<=T**b
        peak=max(peak,fail/T**b)
        cases+=1
    print('HT',sizes,cases,float(peak))

def prior(T,k,s):
    # Full named partitions of two shapes, classes encoded by bit masks.
    def draw(items,r):
        if not items:
            if not r:yield ()
            return
        head,*tail=items
        if r:
            for rest in draw(tail,r-1):yield (1<<head,)+rest
        if len(tail)>=k-1:
            from itertools import combinations
            for group in combinations(tail,k-1):
                for rest in draw([i for i in tail if i not in group],r):
                    yield ((1<<head)+sum(1<<i for i in group),)+rest
    m=(T-s)//k
    def count(r):
        j=(T-r)//k
        return factorial(T)//(factorial(r)*factorial(j)*factorial(k)**j)
    reserve((count(s)+count(s+k))*(1<<T)*(T+1))
    laws=[]
    for r in [s,s+k]:
        parts=list(draw(list(range(T)),r))
        assert len(parts)==count(r)
        c=Counter()
        for mask in range(1<<T):
            for part in parts:
                c[mask,tuple(g for g in part if g&mask)]+=1
        laws.append(c)
    reserve(len(laws[0])*(k+1))
    for t,z in laws[0].items():
        r=sum(g.bit_count()==1 for g in t[1])
        x=s-r
        y=m-(len(t[1])-r)
        assert F(laws[1][t]*count(s),z*count(s+k))==F(y,m)*prod(F(s+i,x+i) for i in range(1,k+1))
    print('likelihood',T,k,s,count(s),count(s+k),len(laws[0]))

def scales():
    for k in [2,3,4,6]:
        reserve(10)
        T=10**36
        A=100000
        b=int(T/k*log(T/(k*A)))
        q=exp(b*log1p(-1/T))
        r=exp(b*log1p(-k/T))
        s=int(A/q)
        s+=(T-s)%k
        n=(T-s)//k
        rel=k*(q-r)/(s*q+k*n*r)
        print('scale',k,s*q,n*r,rel,rel*T**(1/k))
print(sys.version)
for sizes in [(2,2),(1,1,2),(3,1,1),(2,3,1),(4,2,1),(1,1,1,1),(2,2,2,2)]:exact(sizes)
for args in [(4,2,0),(5,2,1),(6,3,0),(6,2,2),(6,4,2)]:prior(*args)
scales()
print('charged',200000-left)

