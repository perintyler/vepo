from itertools import combinations,product
from collections import Counter
from math import log,prod
ops=0
for b,T in ((2,7),(3,5)):
    n=b*b
    A=2
    P=list(combinations(range(n),b))
    total=(1<<b)**T
    sums=Counter()
    choices=Counter()
    observed=[0]*T
    values=[0]*T
    hit=[0]*n
    nullhit=[0]*n
    altp=[0]*n
    exposure=0
    for draws in product(range(1<<b),repeat=T):
        assert ops<160000
        ops+=1
        # binary fractions exact in Python for the chosen horizons
        L=[1]*n
        full=[1]*n
        use=[0]*n
        for t,x in enumerate(draws):
            Q=tuple(sorted(sorted(range(n),key=lambda i:(-L[i],(i+t)%n))[:b]))
            choices[t,Q]+=1
            observed[t]+=sum(L[i] for i in Q)
            values[t]+=sum(L[i] for i in Q if L[i]<A)
            for j,i in enumerate(Q):
                mult=1.5 if x>>j&1 else .5
                if L[i]<A:
                    use[i]+=1
                    L[i]*=mult
                full[i]*=mult
        for i in range(n):
            altp[i]+=full[i]
            exposure+=use[i]*full[i]
            if L[i]>=A:
                hit[i]+=full[i]
                nullhit[i]+=1
        for Q in P:sums[Q]+=prod(A+L[i] for i in Q)
    assert exposure==sum(values)
    assert set(altp)=={total} and set(sums.values())=={total*(A+1)**b}
    assert max(nullhit)<=total/A
    for t in range(T):
        ent=sum((z/total)*log(total/z) for (u,q),z in choices.items() if u==t)
        assert observed[t]/total<=2*b+2*A*ent+1e-8
    print(b,T,len(P),sum(hit)/total,exposure/total,sum(observed)/total,ops,flush=True)
