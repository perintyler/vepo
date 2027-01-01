"""Exhaust 3-vertex directed graphs, including loops and missing vertices."""
from collections import deque
from itertools import product
from walk_controls import execute


def distances(es,x):
    d={x:0}
    q=deque([x])
    while q:
        a=q.popleft()
        for u,v in es:
            if a==u and v not in d:
                d[v]=d[a]+1
                q.append(v)
    return d


def clauses(es,x,d):
    return (d.get(x)==0,
            all(u not in d or (v in d and d[v]<=d[u]+1) for u,v in es),
            all(y==x or any(v==y and u in d and d[u]<n for u,v in es) for y,n in d.items()))


def run(where,build=False):
    vertices=range(3)
    cases=0
    failures=[None]*3
    for flags in product(range(2),repeat=9):
        es=[e for e,f in zip(product(vertices,repeat=2),flags,strict=True) if f]
        expected=distances(es,0)
        for vals in product([None,0,1,2,3],repeat=3):
            d={i:n for i,n in enumerate(vals) if n is not None}
            ok=clauses(es,0,d)
            assert all(ok)==(d==expected)
            if sum(ok)==2:
                k=ok.index(False)
                failures[k]=failures[k] or (es,d)
            cases+=1
    assert all(failures)
    print(cases,"rows, single condition deletions",failures)
