from fractions import Fraction as Q
from itertools import product
from math import comb
import sys
print(sys.version)
c,g=Q(2417,5000),Q(6777,10000)
p=Q(1,4)+c*c/12
assert p<Q(269473,1000000)
assert Q(1,4)+g*g/12-c*(2-3*g*g+g**3)/24<=p
assert Q(1,4)+g*g/12-c*(1-g*g)/12<=p
assert Q(1,4)+(g-c)*g**3/12<=p
def bonus(n):
    return (1-c)**(n+1)/(n+1)+(g-c)*sum(comb(n,i)*c**i*(1-c)**(n-i) for i in range(2,n+1))
assert all(Q(1,3)-(c+bonus(n))/9<=p for n in range(5))
assert Q(1,3)-(c+(g-c)*sum(comb(5,i)*c**i*(1-c)**(5-i) for i in range(2,6)))/9<=p
print('exact',p)
ops=0
# uniform grid payment expectation incl correlated w=b
C,G=float(c),float(g)
for L in [12,48,96]:
    r=[(i+.5)/L for i in range(L)]
    z=y=0
    for a,b,w in product(r,repeat=3):
        ops+=1
        z+=max(min(a,w/C),G*max(a,b))
        y+=max(min(a,b/C),G*max(a,b))
    z/=2*L**3
    y/=2*L**3
    print('owners',L,z,y)
    assert abs(z-(.25+G*G/12-C*(2-3*G*G+G**3)/24))<2/L
    assert abs(y-(.25+G*G/12-C*(1-G*G)/12))<2/L
# d and n normalized witnesses, including e when applicable
for n in range(6):
    L=[60,60,60,24,14,9][n]
    r=[(i+.5)/L for i in range(L)]
    count=0
    for d,*w in product(r,repeat=n+1):
        ops+=1
        if d<=C or (d<=G and sum(v<=C for v in w)>=2) or all(v>d for v in w):count+=1
    z=count/L**(n+1)
    print('witness',n,z,float(c+bonus(n)))
    assert abs(z-float(c+bonus(n)))<2/L
print(ops)
assert ops<3000000
