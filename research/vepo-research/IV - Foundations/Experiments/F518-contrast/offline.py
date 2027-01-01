from fractions import Fraction as Q
from itertools import combinations
from math import comb
cases=[(k,f*k) for k in (3,4,6,8) for f in (2,3)]
units=sum(10*d+24 for d in range(1,81))*len(cases)+4*4*6
assert units==274656 and units<=450000
for i in range(4):
    for j in range(4):
        val=sum((1 if (i in s)==(j in s) else -1) for s in combinations(range(4),2))
        assert Q(val,6)==(1 if i==j else Q(-1,3))
for k,n in cases:
    r=Q(k-1,n-1)
    lam=Q(2*n,k)-1
    assert lam*r>1
    for d in range(1,81):
        B=r**d
        G=B/(k-1)
        A=(B+G)/(2*(1+G))
        for h in range(1,d+1):
            pos=r**h
            neg=pos*(1-Q(h*k,d*(k-1)))
            assert pos>=B
            if k%2==0:
                assert pos-neg>=B+G
                z=(pos-neg)/(1-neg)
                assert z>=2*A and (1-z)*neg+z==pos
        assert all(abs((t+(G-B)/2)/(1+G)-m)==A for t,m in ((B,0),(-G,0),(1,1)))
        # aggregate absolute and signed pair mass by Hamming distance
        scale=Q(2,k)
        assert (scale-1+(n-1)*scale)**d==lam**d
        if k==4 and n==8 and d in (1,2,4,8,16,32,64):
            print(d,float(B),float(A),float(A*(1+lam**d)))
print('units',units)
