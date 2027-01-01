from pareto647 import *
from test647 import native
from fast651 import index,read
from graph650 import pieces,solve,select,all_masks

def checks(p,V,F,G,D,K):
    if p[0]==16:
        facts=certificate(p,F,G,D,K)
        Q,e,h,t,z,child=facts
        for mask in [[],[1,2,3]]:
            for take in [25,46]:
                g,=[g for path,g,n in child if n==take]
                units=[g if u==g else -u for path,u,n in child]
                for i,c in enumerate(G[2:],1):units.extend([-u for u in c] if i in mask else list(c))
                x=model(V,F+Q,tuple(-u for u in units),[],Work())
                assert x is not None
                yield x,policy(x,G,F,D,K,facts)
        if p==(16,0,1):
            obj=native()
            x={i:i in obj['active'] for i in V}
            yield x,policy(x,G,F,D,K,facts)
        return
    pivot=-G[0][0]
    H=groups(G)
    linked=groups([c for c in F if scope(c)&H and len(c)==2 and any(tuple(sorted([-t for t in c]))==tuple(d) for d in F)])
    B=sorted(H|linked)
    assert len(B)<=10
    masks=[frozenset(S) for k in range(len(B)+1) for S in combinations(B,k)]
    K0=[r for r in K if scope(r[2:4])&set(B)]
    affected=[r for r in F if scope(r)&set(B)]
    assert not groups(D.values())&set(B)
    w=Work()
    for k in range(1,len(G)+1):
        for bad in combinations(range(len(G)),k):
            units=[pivot]+[(-1 if i in bad else 1)*g[1] for i,g in enumerate(G)]
            x=model(V,F,tuple(-t for t in units),[],Work())
            if x is None:continue
            assert valid(x,F) and not valid(x,G)
            opt={}
            for S in masks:
                z={i:(not x[i] if i in S else x[i]) for i in groups(affected+G)}
                w.charge('probes',1)
                if valid(z,affected+G):opt[costs(K0,x,S)]=S
            yield x,pareto(opt)

for p,V,F,G,D,K in data():
    chunks=[(path,(r,g),b) for path,j,r,g,b,_ in K]
    parts=pieces(F,G,D,chunks,Work())
    w=Work()
    small,H,N=index(parts,Work())
    counts=Counter()
    for x,opt in checks(p,V,F,G,D,K):
        ref={k:{select(v,i) for i in range(v.ways)} for k,v in solve(parts,x,Work()).items()}
        result=read(small,{i:x[i] for i in N},w)
        assert {k:{select(v,i) for i in range(v.ways)} for k,v in result.items()}==ref
        assert set(opt)==set(result)
        for triple,node in result.items():
            assert node.ways==1 and costs(K,x,select(node,0))==triple
        counts[len(opt)]+=1
    print('checked',p,counts,dict(w))
