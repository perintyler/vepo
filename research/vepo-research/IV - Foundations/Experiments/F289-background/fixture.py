from itertools import product
from collections import Counter
W=('ABCDCBADCCABCD','ABCDCDABCCDCAB','BACDCBDACCDBCA')
pins=((1,0,0,0),(1,2,2,1),(2,2,4,3))
query=(1,0,5,0)
def pos(z,c,i):return [k for k,v in enumerate(z,1) if v==c][i-1]
def prefix(z,t):return tuple(z[:t].count(v) for v in 'ABCD')
def ok(z):return all(len(set(z[j:j+6]))==4 for j in range(9))
def gap(z):return pos(z,'C',5)-pos(z,'A',2)
def hits(z):return tuple(prefix(z,sum(p))==p for p in pins)
for z,h in zip(W,[(1,1,0),(1,0,1),(0,1,1)]):
    assert prefix(z,14)==(3,3,5,3) and ok(z)
    assert hits(z)==h and 1<=gap(z)<=6 and prefix(z,sum(query))!=query
    print(z,h,gap(z))
def blocks(p,q):
    counts=tuple(v-u for u,v in zip(p,q))
    return [''.join(z) for z in product('ABCD',repeat=sum(counts)) if prefix(z,len(z))==counts]
P=((0,0,0,0),)+pins+((3,3,5,3),)
B=[blocks(p,q) for p,q in zip(P,P[1:])]
cost=sum(4**(sum(q)-sum(p)) for p,q in zip(P,P[1:]))
cost+=len(B[0])*len(B[1])*len(B[2])*len(B[3])
assert cost<100000
hist=Counter()
sample=None
for b in product(*B):
    z=''.join(b)
    assert hits(z)==(1,1,1)
    if ok(z):
        hist[gap(z)]+=1
        assert gap(z)>6
        sample=z
assert sample
print(hist,sample,cost)
