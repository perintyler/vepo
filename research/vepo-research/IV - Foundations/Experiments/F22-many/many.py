"""Separate decision oracle, omissions and unique-last programs."""
from collections import Counter
from functools import cache
from math import comb, inf
from itertools import combinations_with_replacement

if not __debug__:
    raise RuntimeError
used=Counter()


def tick(name):
    if used.total()>=150000:
        raise RuntimeError("aggregate")
    used[name]+=1


def direct(n,r):
    @cache
    def solve(worlds,b):
        tick("tree")
        if len(worlds)==1:
            return 0
        if not b:
            return inf
        weight=sum(f.bit_count()==r for f in worlds)
        best=inf
        for m in range(1<<n):
            tick("action")
            answers={}
            for f in worlds:
                answers.setdefault(m&f,[]).append(f)
            cost=m.bit_count()*weight+sum(solve(tuple(w),b-1) for w in answers.values())
            best=min(best,cost)
        return best
    worlds=tuple(f for f in range(1<<n) if f.bit_count()<=r)
    return [n*comb(n,r)-solve(worlds,b) for b in range(1,4)]


@cache
def omit(n,r,b):
    tick("omit")
    if not r:
        return n
    if b==1:
        return 0
    best=0
    for t in range(n+1):
        tick("batch")
        best=max(best,sum(comb(t,j)*omit(n-t,r-j,b-1)
                          for j in range(max(0,r-n+t),min(t,r)+1)))
    return best


@cache
def isolate(n,k,b):
    tick("isolate")
    if k<=1 or b==1:
        return n if k==1 else 0
    best=0
    for m in range(n+1):
        tick("thin")
        v=sum(comb(n-m,k-i)*isolate(m,i,b-1)
              for i in range(max(1,k-n+m),min(k,m)+1))
        best=max(best,v)
    return best


def fixed(n,k,b):
    best=0
    for cuts in combinations_with_replacement(range(n+1),b-1):
        tick("fixed")
        best=max(best,sum((end-start)*comb(start,k-1)
                          for start,end in zip((0,*cuts),(*cuts,n))))
    return best


for n in range(2,5):
    for r in range(1,n):
        ans=direct(n,r)
        assert ans==[omit(n,r,b) for b in range(1,4)]
        print("direct",n,r,ans)
for n in range(2,13):
    for r in range(1,n):
        for b in range(1,5):
            tick("case")
            a=omit(n,r,b)
            z=isolate(n,r+1,b)
            f=fixed(n,r+1,b)
            assert f<=a==z<=comb(n,r+1)
            if b<=2 or r==1:
                assert f==a
            if b==2:
                t=((n+1)*r)//(r+1)
                assert (n-t)*comb(t,r)==a
            if (n,r,b)==(8,2,3):
                assert (a,f)==(43,42)
                print("gap",n,r,b,a,f)
print("finite",used,used.total())
for k in [2,3,10,100]:
    loss=1.0
    for b in range(2,2049):
        tick("static")
        loss=1-(1+loss/(k-1))**(1-k)
        if b in (8,32,128,2048):
            print("static k,b,b*loss,target",k,b,round(b*loss,7),round(2*(k-1)/k,7))
print(used,used.total())

