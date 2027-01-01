from inputs import *
from circuit import solve,Circuit
import random
rng=random.Random(1826)
pairs=0
for n in range(2,9):
    for j in range(14):
        edges=[(-a,b) for a in range(1,n+1) for b in range(1,n+1) if a!=b]
        rng.shuffle(edges)
        k=rng.randrange(0,n*2-1)
        for i in (k,k+3):
            out,_=solve(tuple(sorted(edges[:i])),[0]*n,Circuit())
            pairs+=out[0]<<n
print('scored pairs per 98-case replay',pairs,'plus at most',sum(24<<(2*n) for n in range(3,8)),'in verify')
print('upper total including repeat',2*pairs+sum(24<<(2*n) for n in range(3,8)))
