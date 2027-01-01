from itertools import combinations,product
from synclabel import graph, forbidden, covers, synthesize, color, seek
calls=0
def chi(adj):
    global calls
    order=sorted(range(len(adj)),key=lambda i:-adj[i].bit_count())
    def fit(todo,classes):
        global calls
        calls+=1
        assert calls<=1000000
        if not todo:return True
        i=todo[0]
        for j,bits in enumerate(classes):
            if not bits&adj[i]:
                row=classes.copy()
                row[j]|=1<<i
                if fit(todo[1:],row):return True
            if not bits:break
        return False
    return next(k for k in range(len(adj)+1) if fit(order,[0]*k))
def solve(ps,m):
    bad=forbidden(ps,m)[0]
    adj=graph(sorted(covers(ps,m)[0]),bad)
    k=chi(adj)
    clique,cols=color(adj)
    assert len(clique)<=k<=len(set(cols))
    proof,_=seek(adj,cols)
    if proof is not None:
        assert len(proof)==k and all(adj[i]>>j&1 for i,j in combinations(proof,2))
    return k,bad
cases=visits=0
for n in range(1,4):
    ps=[tuple(range(-1,j)) for j in range(n)]
    edges=[(i,j) for j,row in enumerate(ps) for i in row]
    paths={-1:[()]}
    for j,row in enumerate(ps):paths[j]=[p+((i,j),) for i in row for p in paths[i]]
    def closure(p,m):
        rel={(a,b) for a,b in combinations(p,2) if m[a]&m[b]}
        for y in p:rel|={(x,z) for x in p for z in p if (x,y) in rel and (y,z) in rel}
        return frozenset(rel)
    def signature(m):
        return tuple(closure(p,m) for p in paths[n-1])
    best={}
    for k in range(3):
        for values in product(range(1<<k),repeat=len(edges)):
            best.setdefault(signature(dict(zip(edges,values))),k)
            visits+=len(paths[n-1])
    for values in product(range(4),repeat=len(edges)):
        m=dict(zip(edges,values))
        k,bad=solve(ps,m)
        sig=signature(m)
        assert k==best[sig]
        assert bad=={pair for p,r in zip(paths[n-1],sig) for pair in combinations(p,2) if pair not in r}
        assert signature(synthesize(ps,m)[0])==sig
        cases+=1
print("tiny",cases,visits,calls,flush=True)
total=0
for n in range(1,6):
    edges=list(combinations(range(n),2))
    for bits in range(1<<len(edges)):
        adj=[0]*n
        for b,(i,j) in enumerate(edges):
            if bits>>b&1:adj[i]|=1<<j;adj[j]|=1<<i
        ps=[]
        m={}
        def step(row):
            j=len(ps)
            ps.append(list(row))
            for i,x in row.items():m[i,j]=x
            return j
        hubs=[step({step({-1:1<<i}):1<<i}) for i in range(n)]
        dst=[step({hubs[i]:0 for i in range(n) if i==j or adj[i]>>j&1}) for j in range(n)]
        step({step({dst[j]:1<<j}):1<<j for j in range(n)})
        assert solve(ps,m)[0]==chi(adj)
        total+=1
print("graphs",total,calls)
