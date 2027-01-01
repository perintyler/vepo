from pareto647 import *
from itertools import product
from paths646 import native

def check(P,V,F,G,D,K):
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
    success=0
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
                if not valid(z,affected+G):continue
                a,b,n=costs(K0,x,S)
                opt[a,b,n]=S
            front=pareto(opt)
            assert front
            for s in front.values():
                y=toggle(x,s)
                assert valid(y,F+G) and costs(K,x,s) in front and labels(x,D)==labels(y,D)
            success+=1
            if len(front)>1:print('choice',P,bad,front)
    print('starcheck',P,success,len(masks),dict(w))
if __name__=='__main__':
    for p,V,F,G,D,K in data():
        if p[0]!=16:check(p,V,F,G,D,K)
        if p==(16,0,1):
            facts=certificate(p,F,G,D,K)
            obj=native()
            x={i:i in obj['active'] for i in V}
            result=policy(x,G,F,D,K,facts)
            assert result=={(2,1,1081):[2005,2007],(1,2,1080):[2006]}
            print("native",result)
