from unions283 import *
from random import Random
r=Random(283)
w=Work()
for _ in range(200):
    n=r.randint(2,10)
    p=r.randint(1,min(5,n))
    S={i:[r.randrange(1<<n)for j in range(r.randrange(5))]for i in range(7)}
    A,wit=count(S,p,n,w)
    F=[Counter()for j in range(p+1)]
    for m in range(1<<n):
        j=m.bit_count()
        if j<=p:F[j][sum(not any(not h&~m for h in row)for row in S.values())]+=1
    assert A==F
    assert all(wit[j][0]==min(row)for j,row in enumerate(A))
print(200,w)
n=12
p=6
print(len(join({i:[1<<i]for i in range(n)},p,w)[1]),sum(comb(n,k)for k in range(p+1)))
print(count({i:[]for i in range(n)},p,n,w)[0])
