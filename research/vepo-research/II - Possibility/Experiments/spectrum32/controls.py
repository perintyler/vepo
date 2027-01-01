from forest import *
from contexts import components
from itertools import product
from random import Random
rng=Random(3201)
points=vectors=0
for it in range(80):
    n=rng.randrange(8)
    g=[rng.randrange(-5,6) for i in range(n)]
    f=[]
    for i in range(2,n+1):
        j=rng.randrange(1,i)
        if rng.randrange(2): i,j=j,i
        x=rng.randrange(4)
        if x: f.append((-i,j))
        if x==3: f.append((-j,i))
    t=rng.randrange(-2,10)
    off=rng.randrange(1<<n) if it%3==0 else 0
    best=0
    for a in product(range(3),repeat=n):
        vectors+=1
        if any(a[-x-1]>a[y-1] for x,y in f): continue
        hi=sum(1<<i for i,v in enumerate(a) if v)
        if hi&off: continue
        lo=sum(1<<i for i,v in enumerate(a) if v==2)
        blocks=list(components(f,hi^lo))
        scores=[value(lo,g)]
        for c in blocks: scores+=[z+value(c,g) for z in scores]
        points+=len(scores)
        best=max(best,sum(min(x,y)>=t for x,y in zip(scores,reversed(scores))))
    for mode in ['match','quantile']:
        b=Budget(mode)
        p=forest(g,f,off,b)
        assert choose(p,t,b)[0]==best
assert vectors<=200000 and points<=1000000
print('tiny',vectors,points)
def stars(k):
    g=[]
    f=[]
    for i in range(k):
        j=5*i+3
        g.extend(v*(1<<i) for v in [-1,-1,-1,2,2])
        f.extend([(-j+1,j),(-j+2,j),(-j,j+1),(-j,j+2)])
    b=Budget()
    row=forest(g,f,0,b)[2*k]
    assert len(row)==1<<k and len({x.s for x in row})==len(row)
    assert len({x.center2() for x in row})==1
    print('stars',k,len(row),b.tests)
for k in range(1,7): stars(k)
b=Budget()
p=forest(list(range(24)),[],0,b)
print('isolates',sum(map(len,p.values())),b.tests)
