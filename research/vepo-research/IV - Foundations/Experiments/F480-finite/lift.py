from random import Random
from itertools import combinations
rng=Random(480)
units=0
def trial(count):
    global units
    n=len(count)
    assert units+8*n<=650000
    units+=8*n
    a=[i for i,x in enumerate(count) for _ in range(x)]
    assert len(a)%3==0 and len(a)>=9
    d=[0]*(n+1)
    while a:
        m=3 if len(a)>=18 else len(a)//3
        block,a=a[:3*m],a[3*m:]
        rows=[block[j::m] for j in range(m)]
        assert all(len(set(row))==3 for row in rows)
        paired=m==3
        for row in rows:
            d[row[0]]+=2
            d[row[-1]]-=2
        if paired:
            pending=[r.copy() for r in rows]
            for x,y in combinations(range(3),2):
                e=pending[x].pop()
                z=next(t for t in pending[y] if t!=e)
                pending[y].remove(z)
            lo=max(row[0] for row in rows)
            hi=min(row[-1] for row in rows)
            if lo<hi:
                d[lo]-=1
                d[hi]+=1
    current=price=r=0
    worst=0
    imbalance=0
    for i in range(n):
        current+=d[i]
        price+=current
        r=(r+count[i])%3
        imbalance+=int(r!=0)
        if i%3==2:worst=max(worst,current)
    error=3*price-10*n-imbalance
    assert abs(error)<=120*(1+sum(x<3 for x in count))
    return error
for n in (12,30,90,300):
    largest=0
    for _ in range(120):
        count=[3]*n
        for _ in range(3*rng.randint(1,3)):
            while count[t:=rng.randrange(n)]==0:pass
            count[t]-=1
        largest=max(largest,abs(trial(count)))
    print(n,largest)
print('charged incl replay',2*units)
