"""Exact inverse learning. Binary words, positive length, scalar endpoints."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import prod
from random import Random

def vec(x,A):
    return tuple(sum(a*b for a,b in zip(x,col)) for col in zip(*A))

def inv(A):
    n = len(A)
    m = [list(map(Q,row))+[Q(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        i = next(i for i in range(j,n) if m[i][j])
        m[i],m[j] = m[j],m[i]
        m[j] = [x/m[j][j] for x in m[j]]
        for i in range(n):
            if i!=j:
                m[i] = [x-m[i][j]*y for x,y in zip(m[i],m[j])]
    return [row[n:] for row in m]

def evaluate(f,x):
    u = (1,)
    for pair,b in zip(f,x):
        u = vec(u,pair[b])
    return u[0]

def tensor(u,v):
    return tuple(x*y for x in u for y in v)

def insert(basis,row):
    v = list(map(Q,row))
    for j in range(len(v)):
        a = v[j]
        if not a: continue
        if j not in basis:
            basis[j] = tuple(x/a for x in v)
            return True
        v = [x-a*y for x,y in zip(v,basis[j])]
    return False

def witness(f,h,z):
    # Return an accepted word with f*h != 1, or certify f*f*h=f.
    active = [((),(1,),(1,))]
    for F,H in zip(f,h):
        nxt = []
        pivots = {}
        for p,u,v in active:
            for b in (0,1):
                a,c = vec(u,F[b]),vec(v,H[b])
                if insert(pivots, tensor(tensor(a,a),c)+a):
                    nxt.append((p+(b,),a,c))
        active = nxt
    return next((p for p,u,v in active if u[0] and u[0]*v[0]*z!=1),None)

def count(f,h,z,allowed):
    state = (1,)
    for F,H,bits in zip(f,h,allowed):
        # Direct product with the byte fixed before summing.
        def matrix(c):
            return [tensor(a,b) for a in F[c] for b in H[c]]
        if not bits: return 0
        state = tuple(map(sum,zip(*(vec(state,matrix(c)) for c in bits))))
    return z*state[0]

def learn(f):
    L = len(f)
    @cache
    def g(x):
        y = evaluate(f,x)
        return Q(1,y) if y else Q(0)
    # A first positive example without enumeration.
    first = witness(f,[[[[0]],[[0]]] for _ in f],1)
    if first is None:
        return None
    P = [[first[:i]] for i in range(L+1)]
    S = [[first[i:]] for i in range(L+1)]
    z = g(first)
    passes = 0
    while True:
        passes += 1
        h = []
        for i in range(1,L+1):
            B = inv([[g(p+s) for s in S[i]] for p in P[i]])
            h.append([[vec([g(p+(b,)+s) for s in S[i]],B)
                       for p in P[i-1]] for b in (0,1)])
        x = witness(f,h,z)
        if x is None:
            return h,z,passes,tuple(map(len,P)),g.cache_info().misses
        assert g(x) and evaluate(h,x)*z!=g(x)
        added = False
        for i,b in enumerate(x):
            y = x[i+1:]
            right = [g(q+y) for q in P[i+1]]
            for p,row in zip(P[i],h[i][b]):
                q = p+(b,)
                if sum(a*t for a,t in zip(row,right))!=g(q+y):
                    P[i+1].append(q)
                    S[i+1].append(y)
                    added = True
                    break
            if added: break
        assert added

def validate(f,details=False):
    L = len(f)
    res = learn(f)
    truth = {x for x in product((0,1),repeat=L) if evaluate(f,x)}
    if not truth:
        assert res is None
        return 0
    h,z,it,widths,m = res
    for x in product((0,1),repeat=L):
        assert evaluate(f,x)*evaluate(h,x)*z==int(x in truth)
    for masks in [[(0,1)]*L,[(i%2,) if i%3 else (0,1) for i in range(L)]]:
        assert count(f,h,z,masks)==sum(all(b in mask for mask,b in zip(masks,x)) for x in truth)
    if details and L>2: assert widths[L//2]==2**(L//2)
    if details: print("profile",L,it,widths,m)
    return it

def cauchy(n):
    # Row [1,t] updates t by that position's contribution.
    f = []
    for i in range(2*n):
        w = 2**(i%n)
        if not i: f.append([[[1,1+b*w]] for b in (0,1)])
        elif i==2*n-1: f.append([[[b*w],[1]] for b in (0,1)])
        else: f.append([[[1,b*w],[0,1]] for b in (0,1)])
    return f

rng = Random(61)
passes = []
for _ in range(40):
    L = rng.randrange(1,5)
    widths = [1]+[2]*(L-1)+[1]
    f = [[[[rng.randrange(3) for _ in range(n)] for _ in range(m)] for b in (0,1)]
         for m,n in zip(widths,widths[1:])]
    passes.append(validate(f))
print("random",len(passes),sum(passes),max(passes),passes.count(0))
for n in (1,2,3):
    f = cauchy(n)
    validate(f,True)

f = [[[[1]],[[p]]] for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53)]
h,z,it,widths,m = learn(f)
assert count(f,h,z,[(0,1)]*len(f))==2**len(f)
print("product",len(f),it,widths,m)
for vals in ((0,0,0,0),(0,7,0,0),(1,2,3,0)):
    validate([[[[1,0]],[[0,1]]],[[[vals[2*i+b]] for i in range(2)] for b in (0,1)]],True)
