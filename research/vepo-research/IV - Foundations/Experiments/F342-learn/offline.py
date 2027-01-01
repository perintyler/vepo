from itertools import product
from functools import cache
from math import comb
used=0
def charge(q=1):
    global used
    assert used+q<=850000
    used+=q
for n in range(3,8):
    N=1<<n
    bits=[1<<i for i in range(n)]
    r=(n-1)//2
    C=comb(n-1,r)
    H=comb(n,r)
    pairs=[(x|1,x|2) for x in range(0,N,4) if x.bit_count()==r-1]
    D=len(pairs)
    assert D==comb(n-2,r-1)
    @cache
    def masks(u,z):
        if u.bit_count()==1:
            return {((1<<z)|(1<<(z|u))) if z.bit_count()==r else 0}
        opts=set()
        for b in bits:
            if b&u:
                a=masks(u^b,z)
                d=masks(u^b,z|b)
                charge(len(a)*len(d))
                opts.update(i|j for i in a for j in d)
        return opts
    count=None
    if n<=5:
        family=masks(N-1,0)
        assert all(v.bit_count()==2*C for v in family)
        count=len(family)
        assert count>=1<<D
    gains=0
    signs=list(product((-1,1),repeat=D)) if D<=6 else [tuple(1 if j%t else -1 for j in range(D)) for t in range(1,D+1)]
    for world in signs:
        w=[2*int(x.bit_count()==r) for x in range(N)]
        for h,(a,b) in zip(world,pairs):
            w[a]+=h
            w[b]-=h
        @cache
        def best(z,u):
            if u.bit_count()==1:
                return w[z] if z.bit_count()==r else 0
            charge(u.bit_count())
            return min(best(z,u^b)+best(z|b,u^b) for b in bits if b&u)
        charge(N*n)
        fixed=min(sum(w[x] for x in range(N) if not x&b) for b in bits)
        assert best(0,N-1)==2*C-D
        assert fixed==2*C-abs(sum(world))
        gains+=fixed>best(0,N-1)
    print(n,C,D,count,len(signs),gains)
print("units",used)
