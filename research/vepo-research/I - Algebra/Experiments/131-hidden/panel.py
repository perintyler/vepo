from hidden import learn
from verify_prices import history
from optima import recover
from staircase import staircase,polynomial,evaluate
from pathlib import Path
import json
from math import prod
from itertools import product
from collections import defaultdict
jobs,edges,_=history()
n=len(jobs)
def parts(g):
    if not g:
        yield ()
        return
    v=g[-1]
    for p in parts(g[:-1]):
        yield p+((v,),)
        for j,b in enumerate(p):
            yield p[:j]+(b+(v,),)+p[j+1:]
for h,name in [(3,'all3.json'),(4,'cert4.json')]:
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    costs=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    z=recover(costs,edges,x,q,f)
    assert z.exact
    active=[i for i,d in enumerate(z.domains) if len(d)>1]
    D=[z.domains[i] for i in active]
    dims=list(map(len,D))
    def labels(y):
        v=list(x)
        for i,d,a in zip(active,D,y):v[i]=d[a]
        return v
    triples=[(tuple(range(i,i+3)),set()) for i in range(len(D)-2)]
    touched=defaultdict(set)
    for i,job in enumerate(jobs):
        for path,_,_ in job:
            touched[path.split(b'/')[0] if b'/' in path else b''].add(i)
    directory=[]
    for group in touched.values():
        base={x[i] for i in group if i not in active}
        scope=tuple(j for j,i in enumerate(active) if i in group and set(D[j])-base)
        if scope:directory.append((scope,base))
    for mode,groups in [('reference',[]),('review',triples),('directory',directory)]:
        if any(len(g)>4 for g,base in groups):
            print(h,mode,'cap',len(groups),max(len(g) for g,b in groups))
            continue
        M=len(groups)*h+1
        factors=[]
        for (i,j),rel in z.pairs.items():
            factors.append(((active.index(i),active.index(j)),lambda a,i=i,j=j,rel=rel:
                            M*int((z.domains[i][a[0]],z.domains[j][a[1]]) not in rel)))
        for g,base in groups:
            factors.append((g,lambda a,g=g,base=base:len({D[i][v] for i,v in zip(g,a)}-base)))
        poly=polynomial(dims,factors)
        vals={}
        for y in product(*(range(d) for d in dims)):
            v=labels(y)
            direct=sum(len({v[active[j]] for j in g}-b) for g,b in groups)
            if z.accepts(v):
                assert direct==evaluate(poly,y)
                vals[y]=direct
            else:assert evaluate(poly,y)>=M
        best=min(vals.values())
        W=[x0 for x0,c in vals.items() if c==best]
        r=staircase(dims,poly,lambda p:max(W,key=lambda v:evaluate(p,v)))
        degree=max(2,max(map(len,poly),default=0))
        hidden=learn(dims,degree,lambda p:max(W,key=lambda v:evaluate(p,v)))
        assert hidden.blocks==r.blocks
        assert {v for v in product(*(range(m) for m in dims)) if hidden.accepts(v)}==set(W)
        print("hidden",h,mode,degree,hidden.rank,hidden.columns,hidden.calls,hidden.bits,flush=True)
        for part in parts(tuple(range(len(active)))):
            ok=prod(len({tuple(y[i] for i in b) for y in W}) for b in part)==len(W)
            assert ok==all(any(set(a)<=set(b) for b in part) for a in r.blocks)
        print(h,mode,len(groups),max(map(len,poly),default=0),best,len(W),r.rank,r.columns,r.calls,
              [[active[i] for i in b] for b in r.blocks],flush=True)
