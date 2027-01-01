from itertools import product
from collections import Counter
from math import prod,log
ops=0
for seed in (0,1,2):
    M=5
    b=2
    A=2
    T=7
    r=4
    total=4**T
    u=v=w=0
    profiles=Counter()
    budgets=Counter()
    for z in product(range(4),repeat=T):
        assert ops<225000
        ops+=1
        L=[1]*M
        Y=[1]*M
        N=[0]*M
        C=[0]*M
        score=[0]*M
        for t,word in enumerate(z):
            Q=sorted(range(M),key=lambda i:(-score[i],(i+seed+t)%M))[:b]
            for j,i in enumerate(Q):
                a=2*((word>>j)&1)-1
                score[i]+=a
                C[i]=min(r,C[i]+1)
                Y[i]*=1+a/2
                if L[i]<A and N[i]<r:
                    N[i]+=1
                    L[i]*=1+a/2
        u+=sum(n*y for n,y in zip(N,Y))
        v+=sum(n*y for n,y in zip(N,L))
        w+=sum(c*y for c,y in zip(C,L))
        profiles[tuple(C)]+=1
        for mask in range(1<<M):
            budgets[mask]+=prod(A+L[i] for i in range(M) if mask>>i&1)
    assert u==v<=w
    assert all(n==total*(A+1)**mask.bit_count() for mask,n in budgets.items())
    H=sum(v/total*log(total/v) for v in profiles.values())
    assert w/total<=2*b*T+2*A*r*H
    print(seed,u/total,w/total,len(profiles),round(H,4),ops)
