from coordinated import optimize
from itertools import product
from random import Random
rng=Random(3101)
count=0
def brute(g,f,off):
    global count
    best={}
    for a in product(range(3),repeat=len(g)):
        count+=1
        if any(a[i] and off>>i&1 for i in range(len(g))): continue
        if any(a[-x-1]>a[y-1] for x,y in f): continue
        sets=[{i+1} for i,v in enumerate(a) if v==1]
        for x,y in f:
            if a[-x-1]==a[y-1]==1:
                left=next(s for s in sets if -x in s)
                right=next(s for s in sets if y in s)
                if left!=right:
                    left.update(right)
                    sets.remove(right)
        hi=sum(1<<i for i,v in enumerate(a) if v)
        lo=sum(1<<i for i,v in enumerate(a) if v==2)
        record=sum(v*x for v,x in zip(g,a)),-hi,-lo
        k=len(sets)
        best[k]=max(best.get(k,record),record)
    return [best[i] for i in range(len(best))]
for j in range(100):
    n=rng.randrange(9)
    f=[(-x-1,y+1) for x in range(n) for y in range(n) if x!=y and rng.randrange(6)==0]
    g=[rng.randrange(-4,5) for i in range(n)]
    off=rng.randrange(1<<n) if j%3==0 else 0
    p,_=optimize(g,f,off)
    assert p==brute(g,f,off)
print('cases',100,'vectors',count)
try: optimize([1]*30,[(-x,y) for x in range(1,16) for y in range(16,31)],0)
except OverflowError as err: print('dense abstain',err)
else: raise AssertionError
