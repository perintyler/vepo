from fractions import Fraction as F
from math import comb,ceil
remaining=100000
worst=F(0)
free=exact=sample=0
for N in [4,16,64,128]:
    for e in [F(7,9),F(4,5),F(9,10),F(31,32)]:
        L=(1+e)/(1-e)
        for U in [L-1,L,L+1,2*L,4*L]:
            q=0 if U<=L-1 else min(2*N,ceil(12*U/(L-1)))
            if q==0:
                assert (1-e)*(1+U)<=1+e
                free+=1
            elif q==2*N:exact+=1
            else:
                if remaining<(N+1)*(q+1):raise RuntimeError('prior cap')
                remaining-=(N+1)*(q+1)
                sample+=1
                for k in range(N+1):
                    bad=0
                    for j in range(q+1):
                        p=F(k,N)
                        lo=max(0,F(j-4,2*q))
                        hi=F(2*j+4,q)
                        mu=1+p*U
                        estimate=(1+e)*(1+lo*U)
                        assert (1+hi*U)<=L*(1+lo*U)
                        if abs(estimate-mu)>e*mu:
                            assert not lo<=p<=hi
                            bad+=comb(q,j)*k**j*(N-k)**(q-j)
                    assert bad*4<=N**q
                    worst=max(worst,F(bad,N**q))
print(free,exact,sample,100000-remaining,float(worst))
