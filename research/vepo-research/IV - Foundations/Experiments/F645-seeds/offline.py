from itertools import combinations,permutations
from math import comb
from collections import Counter
units=30000+2*(256*8+2520*(8+98))+29*128*7+106*(73+12)+4096*7
assert units<=750000
def adj(n,edges):
    A=[0]*n
    for i,j in edges:
        A[i]|=1<<j
        A[j]|=1<<i
    return A
def weak(A,S):
    return all((row&(~S if S>>i&1 else S)).bit_count()<3 for i,row in enumerate(A))
for missed,high in [((4,5,6,7),((4,5),(6,7))),((4,5,5,6),((4,5),(5,6)))]:
    A=adj(8,[(i,j) for i in range(4) for j in range(4,8) if missed[i]!=j]+list(high))
    assert [x.bit_count() for x in A]==[3]*4+[4]*4
    bad={s for s in range(1,255) if not s&1 and weak(A,s)}
    count=0
    for p in permutations(range(1,8)):
        if p[0]>p[-1]:continue
        prefix=[0]
        for v in (0,)+p:prefix.append(prefix[-1]|(1<<v))
        # All cuts avoiding vertex 0 with two or four cyclic transitions.
        if any(prefix[i]^prefix[j] in bad for i,j in combinations(range(1,9),2)):continue
        if any(prefix[i]^prefix[j]^prefix[a]^prefix[b] in bad for i,j,a,b in combinations(range(1,9),4)):continue
        if not count:print("seed",p)
        count+=1
    print(missed,len(bad),count)
E=list((a,b) for a in range(3) for b in range(3,7))
inc=[sum(1<<i for i,e in enumerate(E) if x in e) for x in range(7)]
errors=[x for x in range(4096) if all((x&m).bit_count()<=1 for m in inc)]
assert len(errors)==73
stats=Counter()
for flips in range(128):
    t=flips.bit_count()
    if t>2:continue
    start=0
    x=0
    for i in range(7):
        start|=x<<i
        x^=(flips>>i)&1
    obs={}
    for y in range(128):
        if t+2*((y^start)&~flips).bit_count()>2:continue
        stats[t]+=1
        word=sum((1<<j) for j,(a,b) in enumerate(E) if ((y>>a)^(y>>b))&1)
        for e in errors:
            assert word^e not in obs
            obs[word^e]=y
print("patterns",sorted(stats.items()),"unique",sum(stats.values())*len(errors),"units",units)
