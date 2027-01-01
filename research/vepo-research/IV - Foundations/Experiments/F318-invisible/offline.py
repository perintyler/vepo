from itertools import product
from math import comb
used=0
def reserve(n):
    global used
    assert used+n<=1300000
    used+=n

for r in range(1,7):
    n=2*r
    Z=[sum(1<<(2*i+b) for i,b in enumerate(z)) for z in product(range(2),repeat=r)]
    def parity(x):
        return (x&sum(1<<(2*i) for i in range(r))).bit_count()%2
    def f(x):
        if x.bit_count()!=r:return int(x.bit_count()>r)
        return parity(x&~3)
    reserve((1<<n)*len(Z)+len(Z)*n)
    m=[sum((1-2*parity(x)) for x in Z if x&t==t) for t in range(1<<n)]
    assert not any(sum(m[t^(1<<i)] for i in range(n) if t>>i&1) for t in range(1<<n))
    R=[[sum(f(x|1<<i)-f(x&~(1<<i)) for x in Z if parity(x)==s) for i in range(n)] for s in (0,1)]
    assert all(min(a)==0 for a in R)
    if r!=2: assert all(a+b==len(Z)//2 for a,b in zip(*R))
    print(r,"cost numerators",R[0][:4],R[1][:4],"den",len(Z)//2)
    if r<=4:
        reserve(n*(1<<n))
        unif=[sum(f(x|1<<i)-f(x&~(1<<i)) for x in range(1<<n)) for i in range(n)]
        print("noise cost numerators",unif)
print("units",used)

