from itertools import combinations,permutations
from math import comb,factorial
# orbit pruning costs ≤120 permutations per labeled graph, but charge only
# per possible orbit for generators. n=5 all masks covered by ≤40 reps checked.
units=40*(120*10+32*42+64*(6+10))+10*32
assert units==143040 and units<=700000
n=5
edges=list(combinations(range(n),2))
def image(mask,perm):
    return sum(1<<edges.index(tuple(sorted((perm[i],perm[j]))))
               for a,(i,j) in enumerate(edges) if mask>>a&1)
seen=set()
records=[]
for mask in range(1<<len(edges)):
    if mask in seen:
        continue
    assert len(records)<40
    seen.update(image(mask,p) for p in permutations(range(n)))
    bad=[(1<<i)+(1<<j) for a,(i,j) in enumerate(edges) if mask>>a&1]
    safe=[s for s in range(1<<n) if all(s&e!=e for e in bad)]
    maxs=[s for s in safe if all(s==t or s&t!=s for t in safe)]
    assert len(maxs)<=6
    cover=[sum(1<<s for s in safe if s&m==s) for m in maxs]
    needs=[sum(1<<s for s in safe if s.bit_count()<=k) for k in range(1,n+1)]
    best=[[10000]*n for _ in range(2)]
    for r in range(1,1<<len(maxs)):
        union=a=b=0
        for i,m in enumerate(maxs):
            if r>>i&1:
                union|=cover[i]
                a+=1
                b+=2**(n-m.bit_count())
        for i,h in enumerate(needs):
            if h&union==h:
                best[0][i]=min(best[0][i],a)
                best[1][i]=min(best[1][i],b)
    records.append(best)
assert len(seen)==1024
print("graphs",len(records))
for j in range(2):
    obs=[max(r[j][k] for r in records) for k in range(n)]
    def balanced(m):
        q,r=divmod(n,m)
        return q**(m-r)*(q+1)**r*(2**(n-m) if j else 1)
    assert obs==[max(map(balanced,range(1,k+1))) for k in range(1,n+1)]
    print(j,obs)
print('units',units)
