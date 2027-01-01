from itertools import combinations,product
from makespan import optimize
def subsets(seq):
    for n in range(1<<len(seq)):
        yield {v for i,v in enumerate(seq) if n>>i&1}
def ideals(order,m):
    return sum(all(a not in m or b not in ideal or a in ideal for a,b in order)
               for ideal in subsets(sorted(m)))
def extensions(n):
    pairs=list(combinations(range(n),2))
    for signs in product((-1,0,1),repeat=len(pairs)):
        q={(a,b) if s==1 else (b,a) for (a,b),s in zip(pairs,signs) if s}
        if all((i,k) in q for i,j in q for t,k in q if j==t):
            yield q
assign=instances=feasible=direct=gap=0
for n in range(1,5):
    jobs=list(range(n))
    Q=list(extensions(n)) if n<=3 else []
    for h in range(1,n+1):
        times=list(product(jobs[:h],repeat=n))
        assign+=len(times)
        ext=[q for q in Q if any(all(t[i]<t[j] for i,j in q) for t in times)]
        for arcs in subsets(list(combinations(jobs,2))):
            levels=[t for t in times if all(t[i]<t[j] for i,j in arcs)]
            for m in subsets(jobs):
                instances+=1
                try:z=optimize(n,arcs,m,h)
                except ValueError:
                    assert not levels
                    continue
                feasible+=1
                assert z.levels in levels
                closed=arcs|set(z.barriers)
                for k in jobs:
                    closed|={(i,j) for i,u in closed for v,j in closed if u==v==k}
                assert all(z.levels[i]<z.levels[j] for i,j in closed)
                assert z.tags==ideals(closed,m)==min(1+sum(2**sum(t[i]==r for i in m)-1 for r in range(h)) for t in levels)
                assert z.lower<=z.tags
                if z.lower<z.tags:
                    if not gap:print('gap',n,h,sorted(arcs),sorted(m),z)
                    gap+=1
                if n<=3:
                    direct+=1
                    assert z.tags==min(ideals(q,m) for q in ext if arcs<=q)
print(assign,instances,feasible,direct,gap)
