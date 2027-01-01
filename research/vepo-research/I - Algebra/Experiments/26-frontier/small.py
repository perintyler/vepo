from collections import Counter
from itertools import product,combinations
from math import inf
from graphlib import TopologicalSorter,CycleError
from ancestor_color import Oracle
from optimistic import invariant, matrix
from ancestor_basis import observe


def subsets(rows):
    for n in range(len(rows)+1):
        yield from combinations(rows,n)


def completions(g,pending):
    edges=[(p,q) for p in pending for q in (-1,*g) if p!=q]
    for links in subsets(edges):
        h={-1:[],**{v:list(ps) for v,ps in g.items()}}
        for p,q in links:
            h[p].append(q)
        try:
            TopologicalSorter(h).prepare()
        except CycleError:
            continue
        yield h


def floyd(g,ab,words):
    d={(i,j):0 if i==j else 1 if j in g[i] else inf for i in g for j in g}
    for k,i,j in product(g,repeat=3):
        d[i,j]=min(d[i,j],d[i,k]+d[k,j])
    a,b=ab
    return [min(((x*d[a,v] if x else 0)+(y*d[b,v] if y else 0),v)
                for v in g if (not x or d[a,v]!=inf) and (not y or d[b,v]!=inf))
            if any((not x or d[a,v]!=inf) and (not y or d[b,v]!=inf) for v in g)
            else None for x,y in words]


def run(solver):
    stats=Counter()
    from math import gcd
    words=[(x,y) for x,y in product(range(7),repeat=2) if x+y>=2 and
           (gcd(x,y)==1 or x+y==2)]
    for links in subsets([(1,0),(2,0),(2,1)]):
        g={i:[b for a,b in links if a==i] for i in range(3)}
        for subset in subsets([i for i in g if not g[i]]):
            pending=set(subset)
            for ab in combinations(g,2):
                expected=floyd(g,ab,words)
                attack=invariant(solver,g,pending,ab,stats)
                broken=False
                for h in completions(g,pending):
                    check=floyd(h,ab,words)
                    broken|=check!=expected
                    stats['completions']+=1
                    stats['answers']+=len(words)
                assert broken==bool(attack),(g,pending,ab,attack)
                if attack:
                    v,x=attack
                    h={-1:[],**{j:list(ps) for j,ps in g.items()}}
                    for p in pending:
                        if p!=v:
                            h[p].append(v)
                            try:
                                TopologicalSorter(h).prepare()
                            except CycleError:
                                h[p].pop()
                    assert floyd(h,ab,[x])!=floyd(g,ab,[x])
    print(dict(stats),dict(solver.work))


if __name__=='__main__':
    solver=Oracle(2000)
    try:
        run(solver)
    finally:
        solver.close()
