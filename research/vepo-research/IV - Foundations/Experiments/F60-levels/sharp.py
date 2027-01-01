from fractions import Fraction
from math import comb

def rank(A):
    basis={}
    for row in A:
        v = list(map(Fraction,row))
        for j,x in enumerate(v):
            if not x: continue
            if j not in basis:
                basis[j]=[z/x for z in v]
                break
            v[:]=[a-x*b for a,b in zip(v,basis[j])]
    return len(basis)

for w in range(2,7):
    s = min(3,w)
    X = [i for i in range(1<<w) if 0<i.bit_count()<=s]
    A = [[(i&j).bit_count() for j in range(1<<w)] for i in X]
    r = rank(A)
    t = rank([[int(v>0) for v in row] for row in A])
    assert r==w and t==sum(comb(w,i) for i in range(1,s+1))
    print(w,s,r,t)
