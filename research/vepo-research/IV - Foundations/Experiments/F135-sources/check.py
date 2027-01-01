from fractions import Fraction as F
from itertools import combinations
from math import prod
lines=[{(i+j)%7 for j in (0,1,3)} for i in range(7)]
common=[{0,2*i+1,2*i+2} for i in range(7)]
for H in [lines,common]:
    assert all(len(a)==3 for a in H)
    assert all(len(a&b)==1 for a,b in combinations(H,2))
assert all(sum(v in a for a in lines)==3 for v in range(7))
charge=0
for d in (2,8,32,128,512):
    charge+=128*25
    assert charge<100000
    avoid=F(d-1,d)
    p=1-avoid**3
    hist=[F(0)]*8
    for mask in range(128):
        S={i for i in range(7) if mask>>i&1}
        k=sum(bool(line&S) for line in lines)
        hist[k]+=avoid**(7-len(S))*(1-avoid)**len(S)
    assert sum(hist)==1 and hist[0]==avoid**7
    assert hist[0]**3==(1-p)**7
    assert sum(x*i for i,x in enumerate(hist))==7*p
    y=sum(x*min(F(i,3),1) for i,x in enumerate(hist))
    assert y==1-hist[0]
    print(d,'p',p,'common avoid',1-p,'Fano avoid',hist[0],
          'clipped ratio',float(y/(7*p/3)))
print('charged',charge)
