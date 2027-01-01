from math import comb
from fractions import Fraction as F
from itertools import combinations
units=sum(4**m*5 for m in range(1,9))+200000
assert units<=750000
for m in range(1,9):
    k=(m-1)//2
    n=1<<m
    beta=F(1,10*m)
    a=F(1,5*m)-beta/2**(k+1)
    p=[beta/n+a*(R.bit_count()==1)+(1-beta-m*a)*(R==0) for R in range(n)]
    assert min(p)>0 and sum(p)==1
    cost=[F(S.bit_count(),m)+5*sum(w for R,w in enumerate(p) if not S&R) for S in range(n)]
    opt=min(cost)
    ties=[S for S in range(n) if cost[S]==opt]
    assert ties==[S for S in range(n) if S.bit_count() in (k,k+1)]
    assert len(ties)==sum(sorted((comb(m,j) for j in range(m+1)),reverse=True)[:2])
    # Independent contrast directions by mod-two elimination of zeta rows plus constant.
    rows=[sum(1<<R for R in range(n) if not S&R) for S in ties]
    piv={}
    for row in [(1<<n)-1]+[v^rows[0] for v in rows[1:]]:
        while row.bit_length() in piv:
            row^=piv[row.bit_length()]
        assert row
        piv[row.bit_length()]=row
    print(m,len(ties),len(piv)-1)
print("units",units)
