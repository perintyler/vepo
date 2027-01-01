from math import comb
from fractions import Fraction as Q
from itertools import combinations
used=0
def reserve(c):
    global used
    assert used+c<=1600000
    used+=c
for n in range(2,9):
    for b in range(1,n):
        k=n-b
        ell=k-1+k%2
        m=b+ell
        u=(b-1)//2
        t=u+1
        M=comb(n,b)
        H=(1<<b)-1
        F=(1<<m)-1
        rho=Q(comb(b-1,u)+(comb(b-1,u-ell) if u>=ell else 0),1<<b)
        scores=[]
        reserve(M*((1<<n)+(1<<b)))
        for B in combinations(range(n),b):
            mask=sum(1<<i for i in B)
            marginal={}
            for x in range(1<<n):
                weight=4-(-1)**(u+(x&H).bit_count())
                y=x&mask
                marginal[y]=marginal.get(y,0)+weight
            dev=sum((z-4*(1<<k))**2 for z in marginal.values())
            assert dev==(1<<(b+2*k) if H==mask else 0)
            risk=Q(sum(z for y,z in marginal.items() if y.bit_count()-(y&~F).bit_count()<t<=((y|~mask)&F).bit_count()),4<<n)
            scores.append((risk,mask))
        scores.sort()
        assert scores[0][1]==H and scores[1][0]-scores[0][0]==rho/4
    print("verified n",n)
for n in range(2,101):
    for b in range(1,n):
        reserve(1)
        u=(b-1)//2
        k=n-b
        assert 16*b*comb(b-1,u)**2>=4**b
        assert comb(n-1+k%2,b)**2>=comb(n,b)
print("units",used)

