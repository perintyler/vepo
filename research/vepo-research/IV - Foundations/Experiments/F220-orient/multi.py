from itertools import combinations,product
from collections import Counter
from math import log2,prod
ops=0
def step():
    global ops
    assert ops<320000
    ops+=1

def cost(load):
    return prod(b+1 for b in load.values())
def assign(edges):
    m=len(edges)
    D=max(map(len,edges))
    levels=[0]
    while (1<<(levels[-1] or 1))<=m:
        a=2*levels[-1] if levels[-1] else 1
        if 1<<a>m:break
        levels.append(a)
    owner=[min(e) for e in edges]
    mass={}
    for a in levels:
        B=1<<a
        w=Counter()
        paid=0
        for e in edges:
            if max(w[j] for j in e)<B:
                paid+=1
                w.update(e)
        mass[a]=paid/B
        for i,e in enumerate(edges):
            if opts:=[j for j in e if w[j]==B]:
                owner[i]=min(opts)
            elif a==0:raise AssertionError()
    load=Counter(owner)
    assert len(load)<=D*sum(mass.values())
    for a in levels[1:]:
        assert sum(b>=1<<a for b in load.values())<=D*sum(t for l,t in mass.items() if l>=a)+mass[a]
    C=cost(load)
    bound=D*mass[0]+(3*D+1)*sum(l*t for l,t in mass.items())
    assert log2(C)<=bound+1e-9
    return C,mass
for n in range(2,6):
    worst=1
    ex=None
    E=list(combinations(range(n),2))
    for mask in range(1,1<<len(E)):
        edges=[e for i,e in enumerate(E) if mask>>i&1]
        C,mass=assign(edges)
        best=C
        for orientation in product(*edges):
            step()
            best=min(best,cost(Counter(orientation)))
        if log2(C)/log2(best)>worst:
            worst=log2(C)/log2(best);ex=(mask,C,best)
    print('orient',n,worst,ex,ops)
for n in (2,4,8,16,32,64,128):
    for name,E in [('star',[(0,i) for i in range(1,n*n+1)]),
                   ('grid',[(i,n+j) for i in range(n) for j in range(n)]),
                   ('triple',[(i,n+j,2*n+(i+j)%n) for i in range(n) for j in range(n)])]:
        step()
        C,mass=assign(E)
        print(n,name,round(log2(C),2),mass,ops)
