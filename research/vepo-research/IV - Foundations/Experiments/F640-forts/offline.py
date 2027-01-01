from itertools import combinations
from math import comb
cases=[(5,3,2,10),(7,5,4,3)]
units=10000+sum(sum(comb(comb(n,2),i) for i in range(z+1))*(n*n*(r+2)+sum(comb(n,j) for j in range(1,r+1))) for n,k,r,z in cases)+84*84*8
assert units<=800000,units
def msgs(G,k,r):
    deg=list(map(len,G))
    if min(deg)<k:return False
    M={(i,j):r+1 for i,row in enumerate(G) for j in row}
    for _ in range(r+1):
        nxt={(i,j):min(r+1,1+sum(sorted(M[u,i] for u in G[i] if u!=j)[:deg[i]-k])) for i,j in M}
        if nxt==M:break
        M=nxt
    else:raise AssertionError("unstable")
    return all(1+sum(sorted(M[u,i] for u in row)[:deg[i]-k+1])>r for i,row in enumerate(G))
def safe(G,k,r):
    for i in range(1,r+1):
        for s in combinations(range(len(G)),i):
            if all(len(G[v]-set(s))<k for v in s):return False
    return True
for n,k,r,z in cases:
    stats=[0]*3
    for e in range(z+1):
        for missing in combinations(combinations(range(n),2),e):
            G=[set(range(n))-{i} for i in range(n)]
            for i,j in missing:G[i].remove(j);G[j].remove(i)
            ok=safe(G,k,r)
            relaxed=msgs(G,k,r)
            assert not ok or relaxed
            stats[ok+relaxed]+=1
    print(n,k,r,stats)
# Direct girth-six lift of K6,6 with seven sheets.
def graph(p):
    G=[set() for _ in range(12*p)]
    for i in range(6):
        for j in range(6):
            for x in range(p):
                a=i*p+x
                b=(6+j)*p+(x+i*j)%p
                G[a].add(b);G[b].add(a)
    return G
G=graph(1)
assert msgs(G,5,4) and not safe(G,5,4)
G=graph(7)
assert msgs(G,5,4) and all(len(row)==6 for row in G)
assert all(len(a&b)<=1 for a,b in combinations(G,2))
print("K66 lift",len(G),"units",units)
