from split562 import *
from random import Random
from affine_sweep import envelope
rng=Random(562)
checks=0
for _ in range(400):
    lines=[(rng.randrange(60),rng.randint(1,20),j+1,0) for j in range(10)]+[(60,0,0,0)]
    a,b=rng.randint(-25,-1),rng.randint(1,20)
    all_lines=[(u+i*a,d+i*b,j+i*32,0) for u,d,j,m in lines for i in [0,1]]
    T,L=envelope(all_lines)
    for f in [0,1]:
        C=[(t,u+(f-(j>>5))*a,d+(f-(j>>5))*b,j) for t,(u,d,j,m) in zip(T,L)]
        for t in T+[T[-1]+5]:
            assert min(u+d*t for _,u,d,j in C)==min(u+t*d for u,d,j,m in all_lines if j>>5==f)
        F=bound(C)
        for k in range(41):
            q=F(k)
            opts=[u for u,d,j,m in all_lines if j>>5==f and d<=k]
            if opts:assert q[0]<=min(opts)<=q[1]
            else:assert q is None
            checks+=1
v=lambda t:[2*t,2,Fraction(3,2)+t,10]
assert min(v(2))==2 and v(2)[0]>v(2)[2]
print(checks)
