from itertools import combinations_with_replacement,product
from math import comb
from fractions import Fraction as F
# Same symmetric monotone Boolean table on each edge of a triangle, two triangles.
charge=0
best=0
for d in range(2,7):
    for lengths in combinations_with_replacement(range(d+1),d):
        lengths=lengths[::-1]
        if not 0<sum(lengths)<d*d: continue
        if not all((j<lengths[i])==(i<lengths[j]) for i,j in product(range(d),repeat=2)): continue
        charge+=d**3+250
        assert charge<=180000
        h=[0]*4
        for a,b,c in product(range(d),repeat=3):
            h[(b<lengths[a])+(c<lengths[b])+(a<lengths[c])]+=1
        s=sum(lengths)
        for r in [3,4,6,10,24]:
            A=sum(x*y*(i+j)**r for i,x in enumerate(h) for j,y in enumerate(h))
            B=sum(comb(3,i)*s**i*(d*d-s)**(3-i)*(2*i)**r for i in range(4))
            assert A<=B,(d,lengths,r,A,B)
            best=max(best,A/B)
    print(d,charge,best)
