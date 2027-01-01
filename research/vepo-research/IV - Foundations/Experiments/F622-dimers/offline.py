from itertools import combinations
from math import comb,prod
cases=[(13,2,5),(15,3,7)]
def upto(n,f):return sum(comb(n,i) for i in range(f+1))
units=20000+sum(upto(6,f)*(upto(n,f)*(n+1)+(128+n)+100)+(128+n)*6*(f+1) for n,f,k in cases)
assert units<=750000,units
def subsets(seq,f):
    for i in range(f+1):yield from combinations(seq,i)
def score(n,f,k):
    sites=range(f+1,n-f-2)
    assert len(sites)==6
    w=dict(zip(sites,[10,1,1,1,1,10]))
    panels=[r<<(f+1) for r in range(128) if r.bit_count()<=k<=r.bit_count()+n-7]
    panels+=[((1<<k)-1)<<i for i in range(n-k+1)]
    mass=[[0,0] for r in panels]
    for t in subsets(sites,f):
        y=[(1<<(i+2*(i in t)))-1 for i in range(n)]
        union,common=0,(1<<n)-1
        for s in subsets(range(n),f):
            prev=None
            seen=0
            for i,x in enumerate(y):
                if i in s:continue
                if prev is not None and seen&(prev^x):break
                if prev is not None:seen|=prev^x
                prev=x
            else:
                if 0 not in s and n-1 not in s:assert seen==(1<<(n-1))-1
                mask=sum(1<<i for i in s)
                union|=mask
                common&=mask
        j=union^common
        ends=sum(3<<i for i in t if i+1 not in t)
        assert union and j==(ends if ends.bit_count()==2*f else (1<<n)-1)
        weight=prod(w[i] for i in t)
        for r,a in zip(panels,mass):
            if not j&~r:a[0]+=1;a[1]+=weight
    for r,counts in zip(panels,mass):
        u=v=[(1,1)]+[(0,0)]*f
        for i in sites:
            z=int((r>>i)&3==3)
            u,v=v,[(1,1)]+[(v[h][0]+z*u[h-1][0],v[h][1]+z*w[i]*u[h-1][1]) for h in range(1,f+1)]
        assert counts==list(v[f])
    best=max(a for a,b in mass)
    assert best==comb(min(k,len(sites)+1)-f,f)
    weighted=max(b for a,b in mass)
    block=max(b for r,(a,b) in zip(panels,mass) if r and r//(r&-r)==(1<<k)-1)
    assert f!=2 or block<weighted
    print(n,f,k,len(panels),best,weighted,block)
for c in cases:score(*c)
print("units",units)
