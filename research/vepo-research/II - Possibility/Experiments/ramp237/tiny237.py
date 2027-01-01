from ramp237 import *
from atomic_groups import Groups
from collections import Counter
w=Work()
def oracle(g,s,A,k,n):
    I=[x for x in range(g.universe+1)if all(not g.pred[b]&~x for b in bits(x))]
    dist=[[-k*changes(s,x,y)for y in I]for x in I]
    def multiply(L,R):
        w.charge('relax',len(I)**3)
        C=list(zip(*R))
        return [[max(x+y for x,y in zip(row,col))for col in C]for row in L]
    def matrix(r):
        return [[d+dot(r,y) for y,d in zip(I,row)]for row in dist]
    P=matrix(A[0])
    for r in A[1:]:P=multiply(P,matrix(r))
    V=None
    while n:
        if n&1:V=multiply(V,P) if V is not None else P
        n>>=1
        if n:P=multiply(P,P)
    return max(map(max,V))

g=Groups([0,1],[(-2,1)])
s=[1,1]
k=N
A=[[k+1,-3*k-1],[-2*k,3*k-2]]
for n in [3,k//2,k-2,k-1,k,k+1,2*k]:
    f=Flow()
    v,p,a,b=quotient(g,s,A,k,n,f)
    u=bound(g,s,A,k,n,f,a,b)
    manual=bound(g,s,A,k,n,f,[-2,k],[max(1-k,-n),k])
    assert v==oracle(g,s,A,k,n)==max(1,k-n)==manual<=u
    print(n,v,manual,u-v,p,a,b,f.arc_visits)
rng=Random(237)
D=Counter()
for it in range(96):
    d=rng.randint(1,4)
    s=[rng.randint(1,5)for i in range(d)]
    g=Groups(list(range(d)),[(-i-1,rng.randrange(i)+1)for i in range(1,d)])
    A=[[rng.randint(-14,14)for i in range(d)]for t in range(rng.randint(1,6))]
    k=rng.randint(1,7)
    n=rng.choice([4,9,100,10**12])
    f=Flow()
    v,p,a,b=quotient(g,s,A,k,n,f)
    u=bound(g,s,A,k,n,f,a,b)
    true=oracle(g,s,A,k,n)
    assert v<=true<=u
    if v<true and not D['primal']:print('primal',g.rules,s,A,k,n,v,true,u)
    if true<u and not D['dual']:print('dual',g.rules,s,A,k,n,v,true,u)
    D['primal']+=v<true
    D['dual']+=true<u
    D['exact']+=u==v
    D['visits']+=f.arc_visits
print(D,w)
