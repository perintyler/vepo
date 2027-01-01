from itertools import combinations
from math import comb
units=30000+1024*(15*5+10)+sum((2*k+2)*sum(comb(2*k+2,i) for i in (1,2,3)) for k in (3,5,7,9,11,13,15))+30000
assert units<=750000,units
def deficient(n,edges,k,limit):
    adj=[0]*n
    for a,b in edges:
        adj[a]|=1<<b
        adj[b]|=1<<a
    for i in range(1,limit+1):
        for group in combinations(range(n),i):
            s=sum(1<<a for a in group)
            if all((row&(~s if (s>>a)&1 else s)).bit_count()<k for a,row in enumerate(adj)):
                return group
    return None
E=list(combinations(range(5),2))
for t in range(11):
    count=sum(deficient(5,G,3,3) is None for G in combinations(E,t))
    if count:print(5,t,count)
    assert count==({9:10,10:1}.get(t,0))
for k in (3,5,7,9,11,13,15):
    n=2*k+2
    edges=[(a,b) for a in range(k) for b in range(k,n)]
    assert deficient(n,edges,k,3) is None
    print("bipartite",k,len(edges),n)
# 5 pairs of degree-4 vertices, each pair linked to three low vertices.
# Three degree-5 hubs use the remaining low stubs.
G=[]
for i in range(5):
    G.append((2*i,2*i+1))
    for j in range(3):
        G.extend([(2*i,10+3*i+j),(2*i+1,10+3*i+j),(10+3*i+j,25+j)])
assert len(G)*5<28*9
assert deficient(28,G,3,3)==(0,1,10)
print("low density obstruction",len(G),28,(0,1,10),"units",units)
