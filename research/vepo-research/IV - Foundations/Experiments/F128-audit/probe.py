from joint import certify,verify
from fractions import Fraction as Q
for tree,p in [((0,0,1,1,2),Q(5,8)),((0,0,0,0),Q(1,2))]:
    for k in range(1,4):
        rows=certify(tree,p,k)
        print(tree,k,rows,verify(tree,p,k,rows))
