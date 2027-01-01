from itertools import combinations
from math import log,exp
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
P=[.05,.35,.85]
B=[1.,.8,1.2]
N=240
def parts(d,n):
    if d==1:yield (n,)
    else:
        for i in range(n+1):
            for p in parts(d-1,n-i):yield (i,)+p
def dual(S,a):
    best=-1
    for p in parts(len(S),N):
        charge(1)
        A=sum(t*log(P[i]) for t,i in zip(p,S))/N
        D=sum(t*log(1-P[i]) for t,i in zip(p,S))/N
        z=-a*log(exp(A)+exp(D))+min(b*B[i] for b,i in zip(p,S))/N
        best=max(best,z)
    return best
def primal(E,a):
    best=10
    charge(42*(N+1))
    for j in range(N+1):
        q=j/N
        c=[a*((q*log(q/p) if q else 0)+((1-q)*log((1-q)/(1-p)) if q<1 else 0)) for p in P]
        l,h=0.,2.
        for _ in range(40):
            t=(l+h)/2
            if all(sum(max(0,t-c[i])/B[i] for i in e)<=1 for e in E):l=t
            else:h=t
        best=min(best,h)
    return best
for a in (.1,.6,2,5):
    v={S:dual(S,a) for k in (1,2,3) for S in combinations(range(3),k)}
    for E in [((0,1,2),),((0,1),(1,2)),((0,2),(1,)),((0,),(1,),(2,))]:
        D,S=min((v[S],S) for S in v if any(set(S)<=set(e) for e in E))
        U=primal(E,a)
        print(a,len(E),S,round(D,6),round(U,6))
        assert -1e-9<U-D<.01
print('units with replay',2*units)
