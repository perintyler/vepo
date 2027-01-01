from math import prod
from itertools import combinations
from fractions import Fraction as Q

used=0
def reserve(c):
    global used
    assert used+c<=1600000
    used+=c

for n,w in [(3,2),(4,2),(5,2),(4,3),(5,4)]:
    E=[sum(1<<i for i in u) for u in combinations(range(n),w)]
    size=1<<n
    yset=range(size)
    weights=lambda a:[prod(i+1 if x>>i&1 else a-i-1 for i in range(n)) for x in yset]
    data=weights(8)
    thin=weights(64)
    assert sum(data)==8**n and sum(thin)==64**n
    maximum=Q(0)
    for mask in range(1<<len(E)):
        if (n,w)==(5,2) and mask%4!=(mask//4)%4: continue
        reserve(size*size+size)
        edges=[e for j,e in enumerate(E) if mask>>j&1]
        adj=[sum(1<<j for j in range(n) if any(e>>j&1 and e>>i&1 for e in edges)) for i in range(n)]
        f=[any(e&x==e for e in edges) for x in yset]
        add=delete=0
        for x,px in enumerate(data):
            support=x
            for i in range(n):
                if x>>i&1: support|=adj[i]
            for u,pu in enumerate(thin):
                assert f[x&~u]==f[x&~(u&support)]
                assert f[x|u]==(f[u] or f[x|(u&support)])
                add+=px*pu*(f[x|u]-f[x])
                delete+=px*pu*(f[x]-f[x&~u])
        den=(8*64)**n
        assert max(add,delete)*8<=w*den
        maximum=max(maximum,Q((add+delete)*8,den))
    print(n,w,(1<<len(E))//(4 if (n,w)==(5,2) else 1),"max ambiguity / thinning",float(maximum))
print("units",used)

