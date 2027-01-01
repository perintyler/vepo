from branch379 import *
M=refine([1,2,3,4,5,6],[(1,2),(1,3)],{3,4,5,6},Work(),split=True)
assert len(M)==16 and all(n==2+(3 in S)for S,n in M.items())
print('control',len(M),sum(M.values()))
from random import Random
r=Random(379)
for j in range(36):
    O=list(range(1,5+j%5))
    Q=set(O[2:5])
    C=[(-1,2)]+[tuple(sorted(i*r.choice([1,-1]) for i in r.sample(O,r.randint(2,len(O)))))for _ in range(j%9)]
    M=refine(O,C,Q,Work(),split=True)
    oracle=Counter()
    for bits in product([0,1],repeat=len(O)):
        X={i for i,b in zip(O,bits)if b}
        if valid(X,C):oracle[frozenset(X&Q)]+=1
    assert M==oracle
print('matched',36)
