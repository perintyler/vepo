from itertools import permutations,combinations
from collections import Counter,defaultdict
from math import factorial
bound=2*6*6+6*6*2+24*6
units=8*factorial(8)+bound*(128*9+60)
assert units<=900000
Y=tuple(map(frozenset,["","ab","acd","defg","abefh","acdfgh","bcdefgh"]))
D=defaultdict(list)
for p in permutations("abcdefgh"):
    x=tuple(frozenset(p[:i]) for i in range(1,8))
    M=tuple(i for i in range(7) if x[i]==Y[i])
    if len(M)>=2:D[tuple(i+1 for i in M)].append(x)
print(sorted((k,len(v)) for k,v in D.items()))
assert set(D)=={(2,5),(3,6),(4,7)}
X=sum(D.values(),[])
assert len(X)==bound
R=set(range(7))
def panel(G,I):
    return {i for i in I if any(x[i]!=G[0][i] for x in G)}
def split(G,P):
    g=defaultdict(list)
    for x in G:g[tuple(x[i] for i in P)].append(x)
    return g.values()
print("one",len(panel(X,R)))
assert len(panel(X,R))==7
depths=Counter()
best=[]
for k in range(8):
    for P in combinations(range(7),k):
        v=k+max(len(panel(g,R.difference(P))) for g in split(X,P))
        depths[v]+=1
        if v<=6:best.append(tuple(i+1 for i in P))
assert min(depths)==6
print("two",sorted(depths.items()),best[:6])
for g in split(X,[0]):
    forced={i for i in R-{0} if all(x[i]!=Y[i] for x in g)}
    h=1+len(forced)+max(len(panel(z,R-{0}-forced)) for z in split(g,forced))
    assert h==5
    print("first",next(iter(g[0][0])),"second",sorted(i+1 for i in forced),"work",h)
print("units",units)
