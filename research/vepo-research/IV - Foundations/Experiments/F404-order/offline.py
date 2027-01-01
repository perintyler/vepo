from split_tests import _extend
from itertools import combinations
from math import factorial
units=0
def step(q,L,C):
    global units
    assert units<750000
    units+=1
    return _extend(q,L,C,2**270)
def diff(a,b,L,C=1):
    return step(a,L,step(b,L,C))-step(b,L,step(a,L,C))
for C in (1,2,5):
    counts=[0]*3
    bad=[]
    for L in range(1,401):
        for b,a in combinations(range(1,13),2):
            x=diff(a,b,L,C)
            counts[(x>0)-(x<0)+1]+=1
            if x<0 and len(bad)<5:bad.append((a,b,L,x))
    print('C',C,'negative tie positive',counts,'reversals',bad)
for q in range(1,32):
    assert (q+2)**(q*(q+1))*factorial(q)**(q+1)>(q+1)**(q*(q+1))*factorial(q+1)**q
for b,a in ((1,2),(1,3),(2,4),(3,7),(6,10)):
    print(a,b,[diff(a,b,2**k) for k in (3,6,12,24,48,96)])
print('with replay',2*units)
