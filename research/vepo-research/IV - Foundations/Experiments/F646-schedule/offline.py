from itertools import combinations,permutations
from math import comb
units=30000+2520*(8+98)+4*comb(15,9)*10+200*(127*9+300)
assert units<=800000,units
orders=[]
works=[0]*256
for p in permutations(range(1,8)):
    if p[0]>p[-1]:continue
    bit=1<<len(orders)
    orders.append((0,)+p)
    prefix=[0]
    for v in (0,)+p:prefix.append(prefix[-1]|(1<<v))
    for i,j in combinations(range(1,9),2):works[prefix[i]^prefix[j]]|=bit
    for i,j,a,b in combinations(range(1,9),4):works[prefix[i]^prefix[j]^prefix[a]^prefix[b]]|=bit
def compatible(G):
    adj=[0]*8
    for a,b in G:
        adj[a]|=1<<b
        adj[b]|=1<<a
    success=(1<<2520)-1
    for s in range(2,256,2):
        if not any((row&(~s if s>>i&1 else s)).bit_count()>=3 for i,row in enumerate(adj)):
            success&=~works[s]
            if not success:break
    return success
counts=[0]*4
found=[]
for h in range(4):
    fixed=[(0,a) for a in (2,3,4)]+[(1,a) for a in list(range(2,2+h))+list(range(5,8-h))]
    base=[0]*8
    for i,j in fixed:base[j]+=1
    for rest in combinations(combinations(range(2,8),2),9):
        need=base.copy()
        for i,j in rest:need[i]+=1;need[j]+=1
        if need[2:]!=[4]*6:continue
        counts[h]+=1
        assert sum(counts)<=200
        G=fixed+list(rest)
        allowed=compatible(G)
        if allowed:found.append((G,allowed.bit_count(),orders[(allowed&-allowed).bit_length()-1]))
print("cases",counts,"work",len(found),"examples",found[:1])
waves=[[(i,(i+1)%8) for i in range(t,8,2)] for t in range(2)]
waves+=[[(i,(i+2)%8) for i in range(8) if (i//2)%2==t] for t in range(2)]
assert all(len(set().union(*w))==8 for w in waves)
G=[e for w in waves for e in w]
order=tuple(i*3%8 for i in range(8))
assert (compatible(G)>>orders.index(order))&1
print("square",order,"units",units)
