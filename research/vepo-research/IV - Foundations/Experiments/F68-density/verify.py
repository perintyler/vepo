from fractions import Fraction as Q
from itertools import product
from math import ceil
from random import Random

def rref(rows):
    basis={}
    for row in rows:
        x=list(map(Q,row))
        for i in sorted(basis):
            if x[i]:
                x=[a-x[i]*b for a,b in zip(x,basis[i])]
        k=next((i for i,a in enumerate(x) if a),None)
        if k is None: continue
        x=[a/x[k] for a in x]
        for i,r in basis.items():
            if r[k]: basis[i]=[a-r[k]*b for a,b in zip(r,x)]
        basis[k]=x
    return basis
def kernel(rows,n):
    b=rref(rows)
    return [[Q(int(i==j)) if i not in b else -b[i][j] for i in range(n)]
            for j in range(n) if j not in b]
def rank(rows): return len(rref(rows))


N=6
coords=range(N)
unit=[tuple(Q(i==j) for i in coords) for j in coords]
masks=sorted(range(1<<N),key=int.bit_count)
def inside(rows):
    K=kernel(rows,N)
    return {s:list(map(tuple,kernel(K+[unit[i] for i in coords if not s>>i&1],N))) for s in masks}

def solve(rows):
    b=rref(rows)
    if N in b:return None
    return [b[i][-1] if i in b else Q(0) for i in coords]

def eq(rows,x):
    return [r+(sum(a*b for a,b in zip(r,x)),) for r in rows]

def smallest(sub,x,s):
    rows=eq(sub,x)
    for t in masks:
        if t & ~s:continue
        y=solve(rows+[unit[j]+(Q(0),) for j in coords if not t>>j&1])
        if y is not None: return t.bit_count(),y
    raise AssertionError

rng=Random(68)
sets=moved=0
base=[tuple(Q((i//3)==j) for i in coords) for j in range(2)]
for job in range(18):
    V=base[:]
    x=[1,0,0,1,0,0]
    old=inside(V)
    for i in range(3):
        a=Q(rng.choice([2,3,4,5,6,8]),3)
        W=V+[tuple(rng.randint(-2,2) for _ in coords)] if i!=1 else V+[rng.choice(unit)]
        new=inside(W)
        u=max(masks,key=lambda s:len(new[s])-s.bit_count()/a)
        size,y=smallest(old[u],x,u)
        z=solve(eq(V,x)+eq(new[u],y))
        assert z is not None and u.bit_count()<=a*rank(W)
        moved+=0<u<63
        for s in masks:
            t=s&~u
            gain=len(new[u|s])-len(new[u])
            assert gain<=t.bit_count()/a
            h,_=smallest(new[s],z,s)
            assert h<=size+gain
            sets+=1
        V,x,old=W,z,new
print('systems',18,'sets',sets,'interior maximizers',moved)
