from overlap476 import *
from spelling_cover import hit

def catalog(t,M,L):
    values={}
    near=set()
    witness={}
    entries={1<<i:w for i,w in enumerate(M.prices)}
    L.charge("rows",1<<M.optional.bit_count(),2000000)
    a=[sum(u[0] for m,u in row if not m) for row in M.roots]
    F=[[(m,u) for m,u in row if m] for row in M.roots]
    L.charge("scores",sum(len(row)+1 for row in F)<<M.optional.bit_count())
    for x in subsets(M.optional):
        scores=[v+sum(u[x&m] for m,u in row) for v,row in zip(a,F,strict=True)]
        z=min(scores)
        near.add(sum(1<<i for i,v in enumerate(scores) if v<=z+1))
        c=sum(1<<i for i,v in enumerate(scores) if v==z)
        witness[x]=1<<values.setdefault(c,len(values))
    return M.optional,entries,list(values),near,witness

def cliques(data,L):
    adj={i:{j for j in data if j!=i and data[i][0]&data[j][0]} for i in data}
    def bk(r,p,x):
        L.charge("bk",1,200000)
        if not p:
            if not x:yield tuple(sorted(r))
            return
        u=max(sorted(p|x),key=lambda i:len(p&adj[i]))
        for v in sorted(p-adj[u]):
            yield from bk(r|{v},p&adj[v],x&adj[v])
            p.remove(v)
            x.add(v)
    return list(bk(set(),set(data),set()))

def optimize(D,L,verbose=False):
    gains={}
    memo={}
    exact={}
    def local(n,req):
        key=n,req
        if key not in memo:
            scope,W,clauses,near,mapping=D[n]
            L.charge("local",1,200000)
            menu=hit(near|{clauses[b.bit_length()-1] for b in bits(req)},W,L)
            failed=sum(1<<i for i,m in enumerate(clauses) if not m&menu)
            value=sum(W[b] for b in bits(menu))
            assert not failed&req
            memo[key]=(value,menu,failed)
        return memo[key]
    for i,(_,_,clauses,_,_) in D.items():
        exact[i]=local(i,(1<<len(clauses))-1)
        gains[i]=exact[i][0]-local(i,0)[0]
    groups=cliques(D,L)
    cuts={}
    def fibers(i,s):
        if (i,s) not in cuts:
            row=Counter()
            L.charge("project",len(D[i][-1]))
            for x,v in D[i][-1].items():row[x&s]|=v
            cuts[i,s]=row
        return cuts[i,s]
    if verbose:print("cliques",len(groups),max(map(len,groups)),max(sum(gains[i] for i in g) for g in groups),flush=True)
    best=max(gains.values(),default=0)
    result={min(i for i in gains if gains[i]==best):0} if best else {}
    def search(req):
        nonlocal best,result
        L.charge("outer",1,200000)
        plans={i:local(i,r) for i,r in req.items()}
        remaining={i:r for i,r in req.items() if plans[i][0]<exact[i][0]}
        upper=sum(exact[i][0]-plans[i][0] for i in remaining)
        if upper<=best:return
        candidates=[]
        for i,j in combinations(remaining,2):
            shared=D[i][0]&D[j][0]
            left,right=fibers(i,shared),fibers(j,shared)
            L.charge("collision",len(left))
            u,v=plans[i][2],plans[j][2]
            for x,m in left.items():
                a,b=u&m,v&right[x]
                if a and b:candidates.append((shared.bit_count(),-a.bit_count()*b.bit_count(),i,j,m,right[x]))
        if not candidates:
            best=upper
            result=remaining
            if verbose:print("gain",best,sorted(result),L["outer"],flush=True)
            if verbose:print("menus",[(i,plans[i][1]) for i in result],flush=True)
            return
        _,_,i,j,p,q=min(candidates)
        for n,delta in [(i,p),(j,q)]:
            child=remaining.copy()
            child[n]|=delta
            search(child)
    for group in sorted(groups,key=lambda g:-sum(gains[i] for i in g)):
        if sum(gains[i] for i in group)>best:search({i:0 for i in group})
    selected={i:(local(i,result[i]) if i in result else exact[i]) for i in D}
    assert sum(exact[i][0]-v[0] for i,v in selected.items())==best
    return best,selected

def main():
    A,L,W=Work(),Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
    targets={int(line.split()[1]):int(line.split()[2]) for line in (Path(__file__).parent.parent/'overlap476'/'main.log').read_text().splitlines() if line.startswith('length ')}
    try:
        D={n:catalog(ts[n],make(ts[n],C,W),L) for n in targets}
        print("catalog",dict(L),dict(W),flush=True)
        z,plans=optimize(D,L,True)
        print("result",z,12956-z,[(i,*v[:2]) for i,v in plans.items() if v[2]])
    finally:print("limits",dict(L))
if __name__=="__main__":main()
