from curves428 import *
from spelling_cost import Dictionary,convolve
from random import Random
from itertools import product
r=Random(428)
L=Work()
total=0
for _ in range(12):
    ts=[]
    pairs=[(1,0),(3,1),(1,1),(2,7),(0,1)]
    sums=[[0] for p in pairs]
    for n in range(1,6):
        p=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(p,r.randrange(min(len(p),4)+1))) for _ in range(2)]
        A,B=[Counter({s:r.randrange(1,5) for s in p if r.randrange(2)}) for _ in range(2)]
        t=Param(n,a,b,A,B,L)
        v=per_length(t,L)
        ts.append(v)
        for l,(i,j) in enumerate(pairs):
            c=Counter({s:w for s in p if (w:=i*A[s]+j*B[s])})
            d=Dictionary(n,a,b,c,L)
            vals=d.curve()
            assert vals==[evaluate(h,i,j) for h in v]
            sums[l]=convolve(sums[l],vals,L)
            total+=len(vals)
    z=balanced(ts,L)
    for vals,(i,j) in zip(sums,pairs):
        assert vals==[evaluate(h,i,j) for h in z]
        total+=len(vals)
print(total,dict(L))
f=hull([(0,8),(8,0)])
g=hull(f+((1,1),))
assert compare([Z,f,Z],[Z,g,Z])==(3,1,Fraction(1,2))
