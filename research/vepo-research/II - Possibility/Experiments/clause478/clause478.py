from slices477 import *
from spelling_cost import bits

def graph(D,L):
    start={}
    size=0
    vertices={}
    for n,(v,W,clauses,near,X) in D.items():
        start[n]=size
        for z,c in enumerate(clauses):
            L.charge("eligible",len(near))
            if not any(q&c==q for q in near):
                vertices[1<<(size+z)]=(n,1<<z)
        size+=len(clauses)
    pool=sum(vertices)
    bad=dict.fromkeys(vertices,0)
    for i,j in combinations(D,2):
        a,b=D[i],D[j]
        mask=a[0]&b[0]
        def table(n):
            row=Counter()
            L.charge("project",len(D[n][-1]))
            for x,k in D[n][-1].items():row[x&mask]|=(k<<start[n])&pool
            return row
        U,V=table(i),table(j)
        for z,u in U.items():
            v=V[z]
            L.charge("conflict",u.bit_count()+v.bit_count())
            for k in bits(u):bad[k]|=v
            for k in bits(v):bad[k]|=u
    blocks=defaultdict(list)
    for b,(n,x) in vertices.items():blocks[n,bad[b]].append(b)
    G={}
    info={}
    for k,((n,f),members) in enumerate(blocks.items()):
        L.charge("edges",len(blocks))
        v=1<<k
        info[v]=n,sum(vertices[b][1] for b in members)
        G[v]=sum(1<<z for z,group in enumerate(blocks.values()) if z!=k and not group[0]&f)
    return G,info,size,len(vertices)

def optimize(D,L,verbose=False):
    G,info,alln,possible=graph(D,L)
    if verbose:print("graph",alln,possible,len(G),sum(v.bit_count() for v in G.values())//2,flush=True)
    memo={}
    def local(n,permitted):
        key=n,permitted
        if key not in memo:
            _,W,Q,C,_=D[n]
            L.charge("local",1,200000)
            z=hit(C|{q for j,q in enumerate(Q) if not (permitted>>j&1)},W,L)
            memo[key]=sum(W[b] for b in bits(z)),z
        return memo[key]
    base={n:local(n,0) for n in D}
    best=0
    best_plan={}
    def score(r):
        nonlocal best,best_plan
        allowed=Counter()
        for b in bits(r):
            n,v=info[b]
            allowed[n]|=v
        plans={i:local(i,u) for i,u in allowed.items()}
        gain=sum(base[i][0]-p[0] for i,p in plans.items())
        if gain>best:
            best=gain
            best_plan={i:v[1] for i,v in plans.items() if v[0]<base[i][0]}
            if verbose:print("best",best,best_plan,L["bk"],flush=True)
    def bk(r,p,x):
        L.charge("bk",1,200000)
        if not p:
            if not x:
                L.charge("leaves",1)
                score(r)
            return
        L.charge("pivot",(p|x).bit_count())
        u=max(bits(p|x),key=lambda i:(p&G[i]).bit_count())
        for b in bits(p&~G[u]):
            bk(r|b,p&G[b],x&G[b])
            p^=b
            x|=b
    bk(0,sum(G),0)
    selected={i:(0,best_plan[i] if i in best_plan else base[i][1]) for i in D}
    return best,selected

def main():
    L,W=Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
    targets={int(line.split()[1]):int(line.split()[2]) for line in (Path(__file__).parent.parent/'overlap476'/'main.log').read_text().splitlines() if line.startswith('length ')}
    try:
        D={n:catalog(ts[n],make(ts[n],C,W),L) for n in targets}
        z,plans=optimize(D,L,True)
        print("result",z,12956-z)
    finally:print("limits",dict(L))
if __name__=="__main__":main()
