from spectrum273 import *
from random import Random
r=Random(273)
w=Work()
def peak(S,Z,m):
    V={x for x in product(*(list(indices(q))for q in S))if active(x,Z,m)}
    seen={V.pop()}
    for d in range(1,len(S)+1):
        fringe=list(seen)
        while fringe:
            x=fringe.pop()
            H={v for v in V if sum(a!=b for a,b in zip(v,x))<=d}
            V-=H
            seen|=H
            fringe.extend(H)
        if not V:return d
for t in range(200):
    n=r.randint(2,4)
    k=r.randint(2,3)
    S=[(1<<k)-1]*n
    Z={ij:{ab:r.randrange(16)for ab in product(range(k),repeat=2)if ab[0]!=ab[1]and not r.randrange(3)}for ij in combinations(range(n),2)}
    F=free(Z)
    A=Counter(peak(S,Z,m)for m in range(16)if not m&~F)
    assert spectrum(S,Z,w)==spectrum(S,Z,w,False)==A
print(200,w)
for i in [1,10,100]:
    F=(1<<i)-1
    Z={(0,1):{(0,1):F,(1,0):F}}
    assert spectrum([3]*2,Z,w)=={1:1,2:F}
print('equality',w)
