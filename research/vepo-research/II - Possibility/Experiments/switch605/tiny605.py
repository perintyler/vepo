from cert605 import *
from itertools import product
rng=Random(605)
w=Work()
for trial in range(120):
    d=Diagram(5)
    Q={d.cube(m,rng.randrange(32)&m):rng.randint(-8,8) for m in rng.sample(range(1,32),12)}
    T=signs(d,Q,w)
    V=[direct(d,Q,s) for s in range(32)]
    for i,j in combinations(range(5),2):
        val=[V[s]+V[s|1<<i|1<<j]-V[s|1<<i]-V[s|1<<j] for s in range(32) if not (s>>i&1 or s>>j&1)]
        assert tuple(x for x,_ in T.get((i,j),[(0,0)]*2))==(min(val),max(val))
    for common in [False,True]:
        best=5
        for z in product([-1,0,1] if common else [0,1],repeat=5):
            w.charge('brute',1)
            for (i,j),((a,x),(b,y)) in T.items():
                if z[i]*z[j]*a>0 or z[i]*z[j]*b>0:break
            else:best=min(best,z.count(0))
        assert solve(5,T,w,common)[0]==best
d=Diagram(3)
Q={d.cube(3,3):-1,d.cube(7,7):2}
T=signs(d,Q,w)
assert T[0,1][0][0]==-1 and T[0,1][1][0]==1
Q={d.cube(k,k):1 for k in [3,5,6]}
assert solve(3,signs(d,Q,w),w,True)[0]==1
print('tiny',dict(w))
