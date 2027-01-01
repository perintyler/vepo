from itertools import combinations,product
from math import comb
from collections import Counter
shapes=[(n,1) for n in range(6,11)]+[(6,2)]
units=sum((1<<(n*d))*(n+1)*(n+2) for n,d in shapes)+6*(2*106*16+3*comb(14,6))+64*(15+6*4)+10000
assert units<=750000
def supports(y,d,f):
    def valid(s):
        z=[x for i,x in enumerate(y) if i not in s]
        seen=0
        for a,b in zip(z,z[1:]):
            if (a^b)&seen:return False
            seen|=a^b
        return 0 in s or len(y)-1 in s or seen==(1<<d)-1
    return [set(s) for r in range(f+1) for s in combinations(range(len(y)),r) if valid(s)]
def variable(t):
    return set.union(*t)-set.intersection(*t)
for n,d in shapes:
    stats=Counter()
    for y in product(range(1<<d),repeat=n):
        t=supports(y,d,1)
        if not t:continue
        J=variable(t)
        assert len(J) in (0,n) or len(J)==2 and max(J)-min(J) in (1,n-1)
        stats[len(J)]+=1
    print(n,d,sorted(stats.items()))
n=14
pairs=[{i,i+1} for i in range(3,11,2)]
edges=list(combinations(range(4),2))
allpanels=list(map(set,combinations(range(n),6)))
def check(base,d):
    table=[]
    for u,v in edges:
        y=base(u,v)
        t=supports(y,d,2)
        assert len(t)==4 and all({a,b} in t for a in pairs[u] for b in pairs[v])
        J=variable(t)
        assert J==pairs[u]|pairs[v]
        table.append([J<=a for a in allpanels])
    return table
def two(u,v):
    return [sum(1<<j for j,x in enumerate([u,v]) if i==min(pairs[x]) or i>max(pairs[x])) for i in range(n)]
def copies(u,v):
    y=[(1<<i)-1 for i in range(n)]
    for x in (u,v):
        a=min(pairs[x])
        y[a]=y[a+2]
    return y
z=check(two,2)
assert z==check(copies,n-1)
opt=Counter()
# all panels reduce to one of fifteen possible sets of fully selected vertices
masks=set()
for row in zip(*z):
    masks.add(sum(b<<j for j,b in enumerate(row)))
for g in range(64):
    a=max((g&m).bit_count() for m in masks)
    b=max(sum((g>>j)&1 for j,(u,v) in enumerate(edges) if x not in (u,v)) for x in range(4))
    assert a==b
    opt[a]+=1
print("panels",len(allpanels),"masks",len(masks),"graphs",sorted(opt.items()),"units",units)
