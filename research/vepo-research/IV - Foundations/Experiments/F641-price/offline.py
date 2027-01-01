from math import comb
from fractions import Fraction as Q
from itertools import combinations_with_replacement as lists
grid=[(k,r) for k in (3,5,7,9) for r in range(1,k)]
units=20000+sum((k+j+3)*comb(k+j+r//2,r//2) for k,r in grid for j in range(5))
assert units<=800000,units
for k,r in grid:
    s=r//2
    w=[0]*(r+2)
    w[s]=k+1 if r%2 else 1
    for i in range(s-1,-1,-1):
        w[i]=k+1+k*w[i+1]
    B=Q(w[0],k+1)
    assert B==sum(k**i for i in range(s+r%2))+(0 if r%2 else Q(k**s,k+1))
    equality=[]
    for j in range(5):
        count=0
        for inc in lists([*range(1,s+1),r+1],k+j):
            if 1+sum(inc[:j+1])<=r:continue
            # Only two outgoing values possible after sorting
            t=sum(inc[:j])
            credit=0
            for p,x in enumerate(inc):
                c=1+t+(inc[j]-x if p<j else 0)
                credit+=w[x]-w[min(c,r+1)]
            slack=(k+1)-(1-j)*w[0]-credit
            assert slack>=0,(k,r,j,inc)
            count+=slack==0
        if count:equality.append((j,count))
    h=(r-1)//2
    trees=k+1 if not r%2 else 2
    vertices=trees*sum(k**i for i in range(h+1))
    if not r%2:vertices+=trees*k**(h+1)//(k+1)
    total_degree=vertices*(k+1)-trees
    assert total_degree%2==0 and Q(total_degree,vertices)==k+1-1/B
    print(k,r,str(Q(total_degree,2*vertices)),equality)
print("units",units)
