from adaptive607 import *
from itertools import permutations
d=Diagram(4)
Q={d.cube(m,m):a for m,a in [(1,1),(9,2),(11,1),(12,1),(13,-1)]}
w=Work()
c,F=expand(d,Q,w)
v,L,bad=adaptive(F,7,w)
assert v[:3]==(4,2,2) and fixed(7,bad)[0]==6
print('multiplexer',v,L,fixed(7,bad))
rng=Random(607)
for trial in range(60):
    n=5
    F={m:rng.randint(1,5) for m in rng.sample(range(1,32),7)}
    for m in rng.sample(range(1,32),5):
        if m.bit_count()>1:F[m]=-rng.randint(1,4)
    for j in range(5):F[1<<j]=30
    B=31
    v,L,bad=adaptive(F,B,w)
    def rec(A,x,O=None):
        w.charge('direct',1)
        if all(a>0 for a in project(F,A,x,w).values()):return 1
        opts=[O[A.bit_count()]] if O else bits(B&~A)
        return min(rec(A|1<<j,x,O)+rec(A|1<<j,x|1<<j,O) for j in opts)
    assert rec(0,0)==v[0]
    assert min(rec(0,0,O) for O in permutations(range(5)))==fixed(B,bad)[0]
    assert all(sum(A&x==U for A,U in L)==1 for x in range(32))
print('tiny',dict(w))
