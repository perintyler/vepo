"""Finite oracle checks. No store or native data required."""
from fractions import Fraction
from functools import cache
from itertools import product, combinations
from math import prod

def rank(matrix):
    pivots={}
    for row in matrix:
        v=list(map(Fraction,row))
        while any(v):
            j=next(i for i,c in enumerate(v) if c)
            if j not in pivots:
                pivots[j]=[x/v[j] for x in v]
                break
            v=[x-v[j]*a for x,a in zip(v,pivots[j])]
    return len(pivots)

def projections(n):
    for i in range(n+1):
        yield from combinations(range(n),i)

def project(rows,S):
    return {tuple(row[j] for j in S) for row in rows}

def costs(rows,S):
    @cache
    def depth(group):
        if len(group)==1:
            return 0
        best=999
        for j in S:
            classes={rows[i][j] for i in group}
            if len(classes)>1:
                best=min(best,1+max(depth(tuple(i for i in group if rows[i][j]==v)) for v in classes))
        return best
    fixed=next((len(s) for s in projections(len(rows[0])) if set(s)<=set(S)
                and len(project(rows,s))==len(rows)),999)
    adaptive=depth(tuple(range(len(rows))))
    assert adaptive<=fixed
    return tuple(x if x<999 else None for x in (fixed,adaptive))

H=((1,0),(1,1))
L=((1,1),(1,0))
domain=list(product(range(2),repeat=2))
vector=[[(H[x][y],L[u][v]) for y,v in domain] for x,u in domain]
scalar=[[a*b for a,b in row] for row in vector]
assert all(map(any,scalar))
for S in projections(4):
    r=rank(project(scalar,S))
    n=len(project(scalar,S))
    assert r==len(S)
    fixed,adaptive=costs(scalar,S)
    assert (adaptive==2)==({1,2}<=set(S))
    assert fixed==adaptive
    if S in [(0,3),(1,2),(0,1,2,3)]:
        print("S",S,"rank",r,"rows",n,"fixed/adaptive",fixed,adaptive,
              "vector rows",len(project(vector,S)),"vector probes",costs(vector,S),
              "all rows have some success",all(map(any,project(scalar,S))))
assert rank([[H[x][y]*L[u][v] for u,v in domain] for x,y in domain])==1
assert scalar[3][2:]==[1,0]

# Nonempty rectangle worlds, with or without one promised anchor.
cells=16
for shape in [(2,2),(2,3),(2,2,2)]:
    X=list(product(*(range(n) for n in shape)))
    worlds=[tuple(prod((f>>j)&1 for f,j in zip(flags,x)) for x in X)
            for flags in product(*(range(1,1<<n) for n in shape))]
    assert len(set(worlds))==len(worlds)
    cells+=len(worlds)*len(X)
    star={i for i,x in enumerate(X) if sum(bool(a) for a in x)==1}
    anchored=[row for row in worlds if row[0]]
    for S in projections(len(X)):
        for rows,needed in [(worlds,set(range(len(X)))),(anchored,star)]:
            assert (len(project(rows,S))==len(rows))==(needed<=set(S))
    print(shape,"stars",len(star),"anchor",costs(anchored,tuple(range(len(X)))),
          "nonempty only",costs(worlds,tuple(range(len(X)))))
print("generated scalar cells",cells)
