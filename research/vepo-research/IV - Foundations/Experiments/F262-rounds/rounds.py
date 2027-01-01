from itertools import permutations,product
from collections import Counter
from math import comb,log2
from functools import cache
count=0
def tick():
    global count
    assert count<550000
    count+=1
@cache
def B(n,k):
    return comb(n,(k+1)//2)*comb(n,k//2)
@cache
def dp(n,r):
    if n<2:return 0,0,0
    if r==1:return comb(2*n,n-1),0,comb(2*n,n-1)
    opt=dp(n,r-1)[0],0,dp(n,r-1)[2]
    cost=0
    for t in range(1,n):
        tick()
        b=B(n,t)
        cost+=2*b
        earlier,_,work=dp(n-t,r-1)
        opt=min(opt,(max(b,earlier),t,work+cost))
    j=next(k for k in range(1,n+1) if B(n,k)>=opt[0])
    assert dp(n-j+1,r-1)[0]>=opt[0]
    assert opt[2]<=8*r*opt[0]
    return opt

def transcript(w,r):
    n=len(w)//2
    if n<=1:return ()
    _,t,_=dp(n,r)
    layers=range(1,2*n,2) if r==1 else [*range(1,t+1), *range(2*n-t,2*n)]
    yes=tuple(frozenset(w[:i]) for i in layers)
    return (yes,) if r==1 else (yes,)+transcript(w[t:2*n-t],r-1)

for n in range(2,6):
    tables=[set() for _ in range(4)]
    populations=Counter()
    freq=Counter()
    for a,b in product(permutations(range(n)),permutations(range(n,2*n))):
        w=sum(zip(a,b),())
        for r,table in enumerate(tables,1):
            tick()
            answers=transcript(w,r)
            assert answers not in table
            table.add(answers)
        if n==4:
            for t in range(n):
                cut=w[:t],w[2*n-t:]
                populations[cut]+=1
                for k in range(2*(n-t)+1):
                    tick()
                    freq[cut,frozenset(w[t:t+k])]+=1
    for (cut,s),v in freq.items():
        tick()
        assert v*B(n-len(cut[0]),len(s))==populations[cut]
    print('words',n,len(tables[0]),'conditional tests',len(freq))
for n in range(2,193):
    for r in range(1,13):
        value,t,work=dp(n,r)
        if n==192 and r<=8:print('finite',r,t,round(log2(value),4),round(work/value,4))
c,beta=1,.5
for r in range(2,10001):
    lo=0.
    hi=.5
    for _ in range(36):
        tick()
        a=(lo+hi)/2
        if -a*log2(a)-(1-a)*log2(1-a) < (1-2*a)*c:lo=a
        else:hi=a
    slope=log2((1-a)/a)
    beta=1-slope*(1-beta)/(slope+2*c)
    c=(1-2*a)*c
    if r<=8 or r in (10,100,1000,10000):print('limit',r,*(round(v,6) for v in (a,c,beta,2*r*c/log2(r))))
print('total',count)
