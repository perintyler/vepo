from pair247 import *
from random import Random
rng=Random(247)
w=Work()
B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(3),2)for a,b in product(range(3),repeat=2)if (a==b==0 or a*b==2)]
S,A=make([list(range(3))]*3,B)
d,n,get=distance([3]*3,[5]*3,A,w)
assert (d,n)==(2,3)
print('stars',d,n,[get(i)for i in range(n)])
total=trials=loose=0
for z in range(100):
    k=rng.randint(2,3);size=rng.randint(2,4)
    B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(size),2)for a,b in product(range(k),repeat=2)if not rng.randrange(5)]
    S,A=make([list(range(k))]*size,B)
    L,R=[[rng.randrange(1,1<<k)for i in S]for _ in range(2)]
    X,Y=([x for x in product(*map(indices,Q))if not violation(x,B)]for Q in [L,R])
    if not X or not Y:continue
    mass=len(X)*len(Y)
    assert total+mass<=250000
    total+=mass;trials+=1
    best=min(hamming(x,y)for x in X for y in Y)
    Z={(x,y)for x in X for y in Y if hamming(x,y)==best}
    d,n,get=distance(L,R,A,w)
    assert (d,n)==(best,len(Z))and Z=={get(i)for i in range(n)}
    loose+=d>sum(not a&b for a,b in zip(L,R))
print(total,trials,loose,w)
