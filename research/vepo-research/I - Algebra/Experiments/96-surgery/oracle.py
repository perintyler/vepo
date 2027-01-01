from surgery import compile_index
from choose import Choices
from itertools import product
from collections import Counter
from random import Random
rng=Random(964)
C=Counter()
class Token:
    def __init__(self,x):self.x=x
    def __eq__(self,y):
        C['probes']+=1
        return self.x==y.x

def run(p,q,k,aliases,full):
    g=Choices()
    root=g.weight(range(k),0,k)
    prices={i:rng.randint(-2,3) for i in range(k)}
    n=sum(g[1]+g[2] for g in p+q)
    h=compile_index(p,q,g,root,prices,storage=aliases)
    store=range(n) if aliases is None else aliases
    coverage=Counter(i for a,b,_ in h.edges for i in (a,b))
    assert max(coverage.values(),default=0)<=2
    cases=[]
    for m in range(1<<k):
        s=frozenset(i for i in prices if m>>i&1)
        it=iter(store)
        def emit(plan):
            row=[]
            for i,a,b in plan:
                x=[next(it) for _ in range(a)]
                y=[next(it) for _ in range(b)]
                row.extend(y if i in s else x)
            return row
        x,y=emit(p),emit(q)
        cases.append((sum(prices[i] for i in s),m,s,x,y))
    cases.sort()
    def expected(d):
        for cost,m,s,x,y in cases:
            if len(x)!=len(y) or any(d[i]!=d[j] for i,j in zip(x,y)):return cost,s
        return None
    # independently compare all prefix partitions with the thresholded path
    labels=list(range(h.slots))
    def add(v,x,y):
        a,b=v[x],v[y]
        if a!=b:v[:]=[a if t==b else t for t in v]
    for cost,m,s,x,y in cases:
        if len(x)!=len(y):break
        for i,j in zip(x,y):add(labels,i,j)
        v=list(range(h.slots))
        for i,j,r in h.edges:
            c,t=h.probes[r]
            if (c,sum(1<<u for u in t))<=(cost,m):add(v,i,j)
        assert len(set(labels))==len(set(zip(labels,v)))==len(set(v))
        C['prefixes']+=1
    d=[0]*h.slots
    before=C['probes']
    watch=h.monitor(map(Token,d))
    assert C['probes']-before==len(h.edges)
    assert watch.earliest()==expected(d)
    if full:
        for values in product(range(2),repeat=h.slots):
            d=list(values)
            assert watch.batch(enumerate(map(Token,d)))==expected(d)
            for i in range(h.slots):
                for _ in range(2):
                    d[i]^=1
                    before=C['probes']
                    assert watch.replace(i,Token(d[i]))==expected(d)
                    assert C['probes']-before<=2
                    C['edits']+=1
    elif d:
        for _ in range(22):
            i=rng.randrange(len(d))
            d[i]=rng.randint(0,3)
            before=C['probes']
            assert watch.replace(i,Token(d[i]))==expected(d)
            assert C['probes']-before<=2
            C['edits']+=1
            edits=[(rng.randrange(len(d)),rng.randrange(3)) for _ in range(rng.randint(0,5))]
            for a,b in edits:d[a]=b
            before=C['probes']
            assert watch.batch((a,Token(b)) for a,b in edits)==expected(d)
            assert C['probes']-before<=2*len(set(a for a,b in edits))
            C['batches']+=1
    C.update(cases=1,edges=len(h.edges),shared=aliases is not None)
A=[(i,1-b,b) for i,b in product(range(2),repeat=2)]
for p,q in product(list(product(A,repeat=2)),repeat=2):run(p,q,2,None,True)
print(C)
for _ in range(1050):
    k=rng.randint(1,5)
    p=[(rng.randrange(k),rng.randint(0,2),rng.randint(0,2)) for _ in range(rng.randint(1,7))]
    q=rng.sample(p,len(p))
    if rng.randrange(4)==0:q.append((0,1,0))
    n=sum(g[1]+g[2] for g in p+q)
    a={}
    shared=[a.setdefault(rng.randrange(max(1,n//2)),len(a)) for _ in range(n)]
    run(p,q,k,shared if rng.randrange(2) else None,False)
print(C)
