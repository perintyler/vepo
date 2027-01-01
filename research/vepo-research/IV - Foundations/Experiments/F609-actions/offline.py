from fractions import Fraction as F
from itertools import combinations,permutations
from math import ceil,comb
def check(n):
    pairs=list(combinations(range(n),2))
    edge={p:1<<i for i,p in enumerate(pairs)}
    allsets=1<<len(pairs)
    panels=[sum(edge[i,j] for i,j in pairs if (x<=i<y)!=(x<=j<y)) for x,y in pairs]
    # DP for coverage
    need=[n]*allsets
    need[0]=0
    for d in range(1,allsets):
        need[d]=1+min(need[d&~s] for s in panels if d&s)
    cycles=[]
    for k in range(2,n+1):
        for S in combinations(range(n),k):
            for tail in permutations(S[1:]):
                required=0
                up=down=0
                c=(S[0],)+tail
                for i,j in zip(c,c[1:]+c[:1]):
                    flag=edge[min(i,j),max(i,j)]
                    if i<j:up|=flag
                    else:down|=flag
                    if (j-i)%n!=1:required|=flag
                cycles.append((required,up,down))
    hits=[]
    for bits in sorted(range(1<<n),key=int.bit_count):
        mask=0
        for i,j in pairs:
            arc=(1<<j)-(1<<i)
            if arc&bits and bits&~arc:mask|=edge[i,j]
        hits.append((mask,bits.bit_count()))
    strict=0
    for d in range(allsets):
        cost=next(w for m,w in hits if d&m==d)
        val=max(F((d&u).bit_count()+(d&v).bit_count(),v.bit_count()) for a,u,v in cycles if a&d==a)
        assert ceil(val)==cost and ceil(val/2)==need[d]
        strict+=int(val.denominator!=1)
    print(n,allsets,len(cycles),strict)
units=sum((1<<comb(n,2))*(comb(n,2)+(1<<n)+90)+12000 for n in range(2,6))
assert units<=750000
for n in range(2,6):check(n)
print("units",units)
