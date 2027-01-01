from itertools import product
from math import ceil
from functools import cache
used=0
def charge(q):
    global used
    assert used+q<=860000
    used+=q
def height(p):
    best=0
    for i in range(len(p)):
        j=i
        d=0
        while p[j]!=j:
            j=p[j]
            d+=1
            if d>=len(p):return len(p)
        best=max(best,d)
    return best
assert sum(n*n**(n-1)*n for n in range(3,7))<350000
for n in range(3,7):
    losses=[n]*(n+1)
    for root in range(n):
        for parents in product(range(n),repeat=n-1):
            charge(n)
            p=parents[:root]+(root,)+parents[root:]
            if sum(j==v for j,v in enumerate(p))>1:continue
            h=height(p)
            if h>=n:continue
            lost=n-1-sum(abs(j-v)==1 for j,v in enumerate(p))
            losses[h]=min(losses[h],lost)
    for b in range(1,n):
        assert min(losses[:b+1])==max(0,ceil((n-2)/(2*b-1))-1)
    print(n,losses[1:n],used)

def check(n,b,r):
    # Path rooted at zero, redirect a periodic set of children.
    q=b-1
    parent=[None]+[0 if i%q==r else i-1 for i in range(1,n)]
    depth=[0]*n
    for i in range(1,n):depth[i]=1+depth[parent[i]]
    assert max(depth)<=q
    batches=[[i for i in range(1,n) if depth[i]==d] for d in range(max(depth),0,-1)]
    for x in range(1<<n):
        if x.bit_count() not in (2,3):continue
        for spare in range(n):
            charge(1)
            held=1<<spare
            simulated=x&~held
            seen=0
            skip=0
            for group in batches:
                mask=sum(1<<(0 if i==skip else i) for i in group)
                assert not mask&seen
                if not simulated&seen and (simulated&mask).bit_count()==1:
                    skip=parent[(simulated&mask).bit_length()-1]
                seen|=mask
            assert seen==(1<<n)-1-(1<<skip)
            real=seen&~held
            if skip!=spare:
                real|=1<<skip if (x&real).bit_count()>=2 else held
            assert real.bit_count()==n-1
            if held&x:continue
            if x.bit_count()==3:assert x&real==x
            if x.bit_count()==2:
                i,j=[v for v in range(n) if x>>v&1]
                assert ((x&real).bit_count()==1)==(parent[j]==i)
budget=sum((n-2)*(n-1)//2*n*(n*(n-1)//2+n*(n-1)*(n-2)//6) for n in range(4,12))
assert used+budget<=860000
for n in range(4,12):
    for b in range(2,n):
        for r in range(b-1):check(n,b,r)
print("units",used)
