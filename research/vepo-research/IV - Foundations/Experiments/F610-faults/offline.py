from itertools import combinations,product
from math import comb
from functools import cache
def design(n,d):
    q=0 if n%2==0 else next(j for j in range(1,n+1,2) if j*(n-2*d)>=n)
    odd=[i for i in range(n) if (i+1)*q//n!=i*q//n]
    even=[i for i in range(n) if i not in odd]
    s=len(even)//2
    edges=list(zip(even[:s],even[s:]))
    if q:
        p=q//2
        edges.extend((odd[i],odd[(i+p)%q]) for i in range(q-1))
    assert len(edges)==(n+q)//2-bool(q)
    return edges
def check(n,d):
    edges=design(n,d)
    for i in range(n):
        for a in range(d,n//2+1):
            S={(i+j)%n for j in range(a)}
            e=[(x,y) for x,y in edges if (x in S)!=(y in S)]
            # Crossing graph is a disjoint union of paths.
            adj=[[] for _ in range(n)]
            for x,y in e:
                adj[x].append(y)
                adj[y].append(x)
            unseen=set(range(n))
            score=0
            for v in range(n):
                if v not in unseen or len(adj[v])>1:continue
                k=0
                while v in unseen:
                    k+=1
                    unseen.remove(v)
                    v=next((x for x in adj[v] if x in unseen),-1)
                score+=k//2
            assert not unseen and score>=d
def repeated(n):
    pairs=list(combinations(range(n),2))
    panels=[tuple(int((a<=i<b)!=(a<=j<b)) for i,j in pairs) for a,b in pairs]
    @cache
    def best(row):
        if not any(row):return 0
        return 1+min(best(tuple(max(0,x-y) for x,y in zip(row,c))) for c in panels if any(x*y for x,y in zip(row,c)))
    for row in product(range(3),repeat=len(pairs)):
        if not any(row):continue
        opt=best(row)
        for size in (opt-1,opt):
            W=2*size
            arcs=[(i,i+1,0) for i in range(n-1)]+[(n-1,0,-W)]
            for (i,j),d in zip(pairs,row):
                if d:arcs.extend(((i,j,d),(j,i,d-W)))
            v=[0]*n
            for _ in range(n):
                before=v.copy()
                for i,j,c in arcs:v[j]=max(v[j],v[i]+c)
            assert (v==before)==(size==opt)
            if size==opt:
                for (i,j),d in zip(pairs,row):
                    assert min(v[j]-v[i],W-v[j]+v[i])>=d
units=sum(n*(n//2)*(n//2+1)//2*n*4 for n in range(2,16))
units+=sum((3**comb(n,2))*(2*n*n*n+2*comb(n,2)**2) for n in range(2,5))+30000
assert units<=750000,units
for n in range(2,16):
    for d in range(1,n//2+1):check(n,d)
    print(n,[len(design(n,d)) for d in range(1,n//2+1)])
for n in range(2,5):repeated(n)
# Five cyclic sites, two distinct crossing edges needed after removing
# any single vertex in the sense that at least one crossing edge remains.
for E in combinations(combinations(range(5),2),3):
    assert any(all(v in (x,y) or ((x-i)%5<2)==((y-i)%5<2) for x,y in E)
               for i in range(5) for v in range(5))
print("units",units)
