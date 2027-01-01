from width498 import *
rng=Random(498)
L=Work()
for _ in range(80):
    s=rng.randint(1,31)
    P=[{m:rng.choice([-127,1,128]) for m in subsets(s) if rng.random()<.35} for _ in range(3)]
    T=maximal(P,L)
    for a in subsets(s):
        Q=convert(P,a,L)
        assert T==maximal(Q,L)
        assert all(abs(Q[j][m])==v for (j,m),v in T.items())
def width(c):return next(i for i in (1,2,4) if c<1<<(8*i))
assert width(256-1)==1<width(256)
P=[{1:127,3:1}]
assert width(max(2*abs(v) for v in P[0].values()))==1
assert width(max(2*abs(v) for v in convert(P,2,L)[0].values()))==2
print(80,dict(L))
