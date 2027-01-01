from kernel272 import *
from random import Random
r=Random(272)
w=Work()
def oracle(V):
    A=[[sum(a!=b for a,b in zip(x,y))for y in V]for x in V]
    for h,row in enumerate(A):
        for p in A:
            w.charge("floyd",len(row))
            p[:]=[min(v,max(p[h],z))for v,z in zip(p,row)]
    return A
N=0
for t in range(90):
    n=r.randint(2,3)
    k=r.randint(2,3)
    S=[(1<<k)-1]*n
    Z={ij:{ab:r.randrange(4)for ab in product(range(k),repeat=2)if ab[0]!=ab[1]and not r.randrange(4)}for ij in combinations(range(n),2)}
    Q,L=contract(S,Z,0,3,w)
    for m in range(4):
        V=[x for x in product(range(k),repeat=n)if active(x,Z,m)]
        _,R=query(Q,reduced(Q,Z),m,[image(x,L)for x in V],w)
        A=oracle(V)
        assert all(max(1,v)==A[i][j]for (i,j),v in R.items())
        N+=len(R)
print(90,N,w)
for n in [5,25]:
    Z={(i,j):{(0,1):1,(1,0):1}for i,j in combinations(range(n),2)}
    assert not contract([3]*n,Z,0,1,w)[1]
    assert len(contract([3]*n,{},0,1,w)[1])==n
    print('clique',n,2**n)
