from fractions import Fraction as Q
from math import comb
used=0
def reserve(n):
    global used
    assert used+n<=1500000
    used+=n

for b in range(1,81):
    reserve((b+2)**2)
    acc=[0]
    for i in range(b+1):acc.append(acc[-1]+comb(b,i)*(-1)**i)
    assert max(acc)-min(acc)==comb(b,b//2)
print("interval bounds through 80")
def K(n,w,j):
    return sum((-1)**a*comb(w,a)*comb(n-w,j-a) for a in range(j+1))
def density(n,t,s):
    d=(s-1)//2
    coeff=[Q(K(n,t,j),comb(n,j)) if j%2==0 else Q(0) for j in range(d+1)]
    poly=[sum(c*K(n,w,j) for j,c in enumerate(coeff)) for w in range(n+1)]
    z=sum(v*v*comb(n,w) for w,v in enumerate(poly))/2**n
    assert z==poly[t]
    return [v*v/z for v in poly]
for b in range(2,41,2):
    n=b+1
    t=b//2
    for s in range(1,b+1):
        reserve((n+1)*(1+s//2))
        w=density(n,t,s)
        assert w[t]==w[t+1]
        assert w[t]**2>=Q(s,64)
        if b<=8:
            N=1<<n
            reserve(N*(n+4))
            p=[w[x.bit_count()]*Q(1-(-1)**((x>>1).bit_count()+t),N) for x in range(N)]
            assert sum(p)==1
            v=[p[x]-w[x.bit_count()]/N for x in range(N)]
            for j in range(n):
                for x in range(N):
                    if x>>j&1:v[x^(1<<j)]+=v[x]
            assert all(v[x]==0 for x in range(N) if x.bit_count()<=b-s)
            risks=[sum(p[x] for x in range(N) if (x&~(1<<j)).bit_count()==t) for j in range(n)]
            assert risks[0]==0
            assert all(r==w[t]*Q(comb(b,t),1<<b) for r in risks[1:])
    if b in (2,8,40):print("b",b,"full deficit multiplier",float(w[t]))
print("units",used)

