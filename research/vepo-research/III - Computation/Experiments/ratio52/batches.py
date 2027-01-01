from math import comb,log
from itertools import combinations
from random import Random
import sys
left=300000
def pay(k):
    global left
    if left<k:raise RuntimeError('cap')
    left-=k
def valid(a,b,mask):
    return bool(a&b and a&~b and b&~a and mask&~(a|b))
print(sys.version)
rng=Random(521219)
for N in (4,6,8,10,12):
    mask=(1<<N)-1
    pay(1<<N)
    pool=[x for x in range(1<<N) if x&1 and x.bit_count()==N//2]
    assert 2*len(pool)==comb(N,N//2)
    assert not valid(pool[0],pool[0],mask)
    assert not valid(pool[0],pool[0]^mask,mask)
    for m in [len(pool),len(pool)*3//4]:
        if m<3:continue
        cols=rng.sample(pool,m)
        pay(comb(m,2)+m*N+comb(N,2))
        assert all(valid(a,b,mask) for a,b in combinations(cols,2))
        rows=[sum(((x>>i)&1)<<j for j,x in enumerate(cols)) for i in range(N)]
        ds=[(a^b).bit_count() for a,b in combinations(rows,2)]
        assert sum(ds)==m*N*N//4
        if m==len(pool):assert min(ds)==max(ds)
        print('balanced',N,m,min(ds),max(ds),'max f',min(ds)-1,'pair tests',comb(m,2))
# Normalize nonempty row sets by translating one point to zero.
# Generate distance >=2 subsets recursively before enumerating f.
for m in (2,3,4):
    best=[0]*m
    def extend(rows,rest,sep):
        pay(1+len(rest))
        t=0
        for j in range(1,m+1):
            if 1<<j>len(rows):break
            for bits in combinations(range(m),j):
                pay(1+len(rows))
                v=sum(1<<i for i in bits)
                if len({x&v for x in rows})!=1<<j:break
            else:
                t=j
                continue
            break
        for f in range(1,min(m,sep)):best[f]=max(best[f],t)
        for j,r in enumerate(rest):
            new=[x for x in rest[j+1:] if (x^r).bit_count()>1]
            extend(rows+[r],new,min(sep,min((r^x).bit_count() for x in rows)))
    extend([0],[r for r in range(1<<m) if r.bit_count()>1],m)
    print('projection strength',m,best[1:])
    assert best[1]==m-1
    if m>2:assert best[m-1]==1
print('charged',300000-left)

