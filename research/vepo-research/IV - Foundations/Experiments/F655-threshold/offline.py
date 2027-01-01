from itertools import permutations
from math import factorial,comb
from functools import cache
from collections import defaultdict
units=sum((2*k+1)*factorial(2*k+1)+3*3**(2*k)*(k+1)*3*2**(k-1) for k in range(1,4))+sum(4**k*(k+1)*4 for k in range(1,7))+20000
assert units<=1200000,units
def sub(u):
    x=u
    while True:
        yield x
        if not x:return
        x=(x-1)&u
def full(k):
    n=2*k+1
    y=tuple((1<<(i-1))-1+(1<<i) for i in range(1,n))
    X=[]
    for p in permutations(range(n)):
        a=0
        x=[]
        for i in p[:-1]:
            a|=1<<i
            x.append(a)
        if sum(i!=j for i,j in zip(x,y))<=k:X.append(tuple(x))
    assert len(X)<=(k+1)*3*2**(k-1)
    @cache
    def play(A,U,r):
        if len(A)==1:return 0
        best=n
        for m in sub(U):
            g=defaultdict(list)
            for x in A:g[tuple(z for i,z in enumerate(x) if m>>i&1)].append(x)
            if r==1:
                if len(g)==len(A): best=min(best,m.bit_count())
            else:best=min(best,m.bit_count()+max(play(tuple(t),U^m,r-1) for t in g.values()))
        return best
    return len(X),[play(tuple(X),(1<<(2*k))-1,r) for r in range(1,4)]
@cache
def extra(k,r):
    if r==1 or not k:return k
    best=k
    hit=[sum(1<<(2*j+(j>=t)) for j in range(k)) for t in range(k+1)]
    for m in sub((1<<(2*k))-1):
        g=defaultdict(int)
        for s in hit:g[m&s]+=1
        best=min(best,max(x.bit_count()+extra(c-1,r-1) for x,c in g.items()))
    return best
def D(a,b):return sum(comb(a,i)*comb(b,i)*2**i for i in range(min(a,b)+1))
def C(r,b):return (D(r,b)+D(r-1,b))//2
def cost(k,r):return k+next(b for b in range(k+1) if C(r,b)>k)
for k in range(1,4):
    t,u=full(k)
    assert u==[cost(k,r) for r in range(1,4)]
    print("full",k,t,u)
for k in range(1,7):
    u=[k+extra(k,r) for r in range(1,5)]
    assert u==[cost(k,r) for r in range(1,5)]
    print("threshold",k,u)
for r in range(1,7):
    print("r",r,"capacity",[C(r,b) for b in range(5)],"cost k=1000",cost(1000,r))
print("units",units)
