from clear594 import *
from contextlib import redirect_stdout
from io import StringIO
r=Random(594)
w=Work()
with redirect_stdout(StringIO()):
    for k in range(130):
        rows=[]
        for _ in range(16):
            L=r.sample(range(1,11),r.randint(1,4))
            rows.append((L[0],)+tuple(-t for t in L[1:]))
        U=[(i,) for i in range(1,7)]
        dag,B=solve(rows,U,w)
        F=spectrum(dag,B,w)
        sets=[]
        for s in range(64):
            z,_=simplify_units(rows+[(i+1,) for i in bits(s)],w)
            sets.append(z|{TRUE})
        for t in B:
            ans=Counter(i.bit_count() for i,z in enumerate(sets) if t in z and all(t not in sets[i^(1<<j)] for j in bits(i)))
            assert F[t]==tuple(ans[i] for i in range(1+max(ans)))
print('checked',130*64,dict(w))
n=64
G=[(-i-1,2*n+1+i//2) for i in range(2*n)]+[tuple(-i for i in range(2*n+1,3*n+1))+(3*n+1,)]
dag,B=solve(G,[(i,) for i in range(1,2*n+1)],Work())
F=spectrum(dag,B,Work())
assert F[3*n+1]==(0,)*n+(1<<n,)
print('exponential',F[3*n+1][-1])
