from fractions import Fraction as Q
from collections import defaultdict
from itertools import combinations
K=range(5,22,2)
units=30000+sum(30*sum((k+j+1) for j in range(2,21)) for k in K)+50000
assert units<=750000
n=0
for k in K:
    for r in range(k+1,k+31):
        s=r//2
        w=[Q(1 if r%2 else 1,1 if r%2 else k+1)]
        for i in range(s):w.insert(0,1+k*w[0])
        B=w[0]
        assert k*w[2]<=w[1]<=B/k
        for j in range(2,21):
            for roots in range(k+j+1):
                if roots>=3 and j==2:continue
                cap=w[2]*k if k==5 and j>=3 else w[2]
                assert roots*w[1]+(k+j-roots)*cap<=(j-1)*B
                n+=1
print("prices",n)
# Two terminal encounters need not be a full collision.
# Depth-three meeting for k=5,r=6. Clique vertices have degree at least k+r−1.
G=defaultdict(set)
def edge(a,b):
    G[a].add(b);G[b].add(a)
for a,b in combinations(range(30,41),2):edge(a,b)
for i in range(6):edge(i,i+1)
# endpoints 0,6 roots at distance six through 3
for i in (0,1,5,6):
    for a in range(30,34):edge(i,a)
# 2,4 unmarked with four extra ordinary neighbors each
for c,u in [(2,7),(4,11)]:
    for i in range(u,u+4):
        edge(c,i)
        for a in range(30,35):edge(i,a)
edge(3,15)
for a in range(30,36):edge(15,a)
# Complete the degree of 3 with three ordinary pendant neighbors.
for i in range(16,19):
    edge(3,i)
    for a in range(30,35):edge(i,a)
assert all(len(G[i])==5+(i not in (0,6)) for i in range(19) if i!=15)
assert len(G[15])==7 and [i for i in G[3] if len(G[i])>=7]==[15]
assert all(len(G[i])>=10 for i in range(30,41))
assert all(all(len(G[j])<7 for j in G[i]) for i in (2,4))
# A forbidden set cannot include clique vertices, 15 or any pendant.
# Search all remaining subsets.
for t in range(1,7):
    for S in combinations(range(7),t):
        assert any(len(G[i]-set(S))>=5 for i in S)
print("terminal overlap",len(G),sorted(G[3]),"units",units)
