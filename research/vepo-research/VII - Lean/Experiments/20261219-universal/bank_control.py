"""Universal ID probe against exact shortest-path minima in tiny DAGs."""
from itertools import combinations,product

def rows(g):
    out = {}
    for x in g:
        d = {x:0}
        for p in g[x]:
            for v,k in out[p].items():
                d[v] = min(k+1,d.get(v,k+1))
        out[x]=d
    return out

def winner(row,w):
    all_ids = set.intersection(*(set(row[x]) for x in w))
    return min(((sum(row[x][v] for x in w),v) for v in all_ids),default=None)

def bank(g,k,visible):
    b=len(g)
    h=dict(g)
    for j in range(k+1):
        h[b+j]=[b+j-1] if j else []
    ports = {}
    for x in visible:
        for j in (0,1):
            p=b+k+1+2*x+j
            h[p]=[x,b+j*k]
            ports[x,j]=p
    assert len(h)==len(g)+k+1+2*len(visible)
    return rows(h),ports

def test(g):
    d = rows(g)
    visible = (2,3)
    depth = max(v for x in visible for v in d[x].values())
    total = absent = 0
    for k in (depth,depth+1):
        ext,ports = bank(g,k,visible)
        for n in (2,3,4):
            for w in product(visible,repeat=n):
                pure = winner(d,w)
                assert winner(ext,w)==pure
                sample = w*(k+1)
                recovered = None
                for s in range(n*k):
                    b = ((k+1)*s)//k+1
                    q = [ports[x,int(i<b)] for i,x in enumerate(sample)]
                    score,who = winner(ext,q)
                    assert 0<b<len(q)
                    if pure and pure[0]<=s:
                        assert (score,who)==(len(q)+(k+1)*pure[0],pure[1])
                        if recovered is None:
                            recovered=(s,who)
                    else:
                        assert (score,who)==(len(q)+k*b,len(g))
                    total += 1
                    absent += int(pure is None)
                if recovered is None and k==depth and pure:
                    recovered = (n*k,winner(ext,w)[1])
                assert recovered==pure
    return total,absent

if __name__=="__main__":
    counts = []
    for mask in range(64):
        g = {i:[] for i in range(4)}
        for bit,(i,j) in enumerate(combinations(range(4),2)):
            if mask&(1<<bit):
                g[j].append(i)
        counts.append(test(g))
    print("ordered graphs, thresholds, absent",len(counts),*map(sum,zip(*counts)))
    # At the cap all strict mixed tests agree with infeasibility on this pair.
    fork = {0:[],1:[],2:[0],3:[0]}
    none = {**fork,3:[1]}
    for g in (fork,none):
        d,p=bank(g,1,(2,3))
        assert all(winner(d,[p[x,int(i<b)] for i,x in enumerate((2,3,2,3))])[1]==4
                   for b in (1,3))
        assert winner(d,[p[2,1],p[3,1]])[1]==5
    assert winner(rows(fork),[2,3])==(2,0) and winner(rows(none),[2,3]) is None
