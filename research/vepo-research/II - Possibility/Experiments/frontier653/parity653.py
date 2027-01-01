from test649 import cases,exhaustive
from repair_frontier import Frontier
from collections import Counter
from test647 import native
import sys
if '--saved' in sys.argv:
    from pathlib import Path
    import repair_frontier,repair_cover,repair_index
    assert all(Path(m.__file__).parent==Path.cwd()/'research/possibility' for m in [repair_frontier,repair_cover,repair_index])
def expand(node):
    assert node.count<=32
    out={node.select(i) for i in range(node.count)}
    assert len(out)==node.count
    return out
def result(index,x):
    out={k:expand(v) for k,v in index.prices({i:x[i] for i in index.support}).items()}
    assert set().union(*out.values())==expand(index.masks({i:x[i] for i in index.mask_support}))
    return out
c=Counter()
for args in cases(5,1200):
    engine=Frontier(*args)
    for x,answers in exhaustive(5,*args):
        assert result(engine,x)==answers
        c['queries']+=1
        c['masks']+=sum(map(len,answers.values()))
print('tiny',c)
from pareto647 import *
from test647 import native
from graph650 import pieces,solve,select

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
    plan=pieces(F,G,D,chunks,Work())
    engine=Frontier(F,G,D,chunks)
    counts=Counter()
    for x,opt in checks(p,V,F,G,D,K):
        actual=result(engine,x)
        assert actual=={k:{select(v,i) for i in range(v.ways)} for k,v in solve(plan,x,Work()).items()}
        assert set(opt)==set(actual)
        for triple,masks in actual.items():
            assert all(costs(K,x,S)==triple for S in masks)
        counts[len(opt)]+=1
    print('checked',p,counts,len(engine.support),len(engine.mask_support),dict(engine.work))
