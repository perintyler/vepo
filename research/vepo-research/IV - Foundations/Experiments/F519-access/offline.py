from itertools import product,combinations_with_replacement
from math import comb,ceil
from fractions import Fraction as Q
units=256*comb(10,3)*10+256*64+80*10
assert units==324384 and units<=500000
largest=Q(0)
for y in product((-1,1),repeat=8):
    # N=8, d=1, kernel amplitude one
    def h(i,j):
        return (1 if i!=j else -1)*y[i]*y[j]
    avg=Q(sum(h(i,j) for i in range(8) for j in range(8)),64)
    first=second=0
    for i,j,k in combinations_with_replacement(range(8),3):
        mult=(0,1,3,6)[len({i,j,k})]
        v=h(i,j)+h(i,k)+h(j,k)
        first+=mult*v
        second+=mult*v*v
    assert Q(first,3*8**3)==avg
    largest=max(largest,Q(second,9*8**3))
print("d=1 m=3",largest)
for d in range(1,81):
    w=Q(4**d,1+3**d)
    s=ceil(2*w)+1
    assert 1+Q(4,s)+2*w*w/(s*(s-1))<=4
    if d in (1,2,4,8,16,32,64,80):
        print(d,8**d,s,ceil(w*w))
print("units",units)
