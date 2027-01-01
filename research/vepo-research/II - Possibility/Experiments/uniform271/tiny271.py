from uniform271 import *
from random import Random
r=Random(271)
w=Work()
def test(n,k,T,lo,hi):
    S=[(1<<k)-1]*n
    Q,L=contract(S,T,lo,hi,w)
    out=[]
    for m in range(hi+1):
        if m&~hi or lo&~m:continue
        X={x for x in product(range(k),repeat=n)if active(x,T,m)}
        for x in X:
            y=list(x)
            for i,a,b in L:
                if y[i]==a:y[i]=b;assert tuple(y)in X
            assert inside(y,Q)
        z=0
        while X:
            todo=[X.pop()];z+=1
            while todo:
                x=todo.pop()
                nbr={v for v in X if sum(a!=b for a,b in zip(x,v))==1}
                X-=nbr;todo.extend(nbr)
        assert residual(Q) or z==1
        out.append(z)
    return bool(residual(Q)),out
T={(i,(i+1)%3):{(0,0):1,(0,2):0,(1,0):0}for i in range(3)}
print("triangle",test(3,3,T,0,1),test(3,3,T,1,1))
print("relaxed",test(3,3,{},0,1))
Z=Counter()
for t in range(200):
    n=r.randint(2,4)
    k=r.randint(2,3)
    T={ij:{ab:r.randrange(8)for ab in product(range(k),repeat=2)if ab[0]!=ab[1]and not r.randrange(3)}for ij in combinations(range(n),2)}
    h,v=test(n,k,T,r.choice([0,0,1,2]),7)
    Z[h,max(v)>1]+=1
print(Z,w)
