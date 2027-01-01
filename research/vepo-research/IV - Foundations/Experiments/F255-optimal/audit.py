from itertools import combinations
from math import factorial,prod
from fractions import Fraction
from collections import Counter
count=0
def tick(n=1):
    global count
    assert count+n<=650000
    count+=n

def separates(m,rows,relative):
    if relative:
        rows=[r^rows[0] for r in rows[1:]]
    return len({tuple((r>>i)&1 for r in rows) for i in range(m)})==m

def prob(m,rows,k,relative=True):
    total=0
    for selected in combinations(rows,k):
        tick()
        total+=separates(m,selected,relative)
    return Fraction(total*factorial(k),len(rows)**k)

def orth(m,a,b):
    return (a^b).bit_count()*2==m

def walsh(d):
    return [sum(((x&mask).bit_count()%2)<<x for x in range(1<<d)) for mask in range(1<<d)]

def predicted(d):
    return prod(1-Fraction(1,2**i) for i in range(1,d+1))

for den in (4,8,12):
    cells=[e for e in combinations(range(8),3) if separates(4,e,True)]
    best=0
    freq=0
    for c in combinations(range(den+7),7):
        tick()
        w=tuple(b-a-1 for a,b in zip((-1,)+c,c+(den+7,)))
        v=6*sum(w[x]*w[y]*w[z] for x,y,z in cells)
        if v>=best:
            if v>best:freq=0;best=v
            freq+=1
        if Fraction(v,den**3)==predicted(2):
            assert sorted(w)==[0]*4+[den//4]*4
            assert all(orth(4,i,j) for i,j in combinations([i for i,x in enumerate(w) if x],2))
    assert Fraction(best,den**3)==predicted(2)
    print('grid',den,Fraction(best,den**3),freq)

def bases(prefix,candidates):
    tick()
    if len(prefix)==7:
        yield prefix
    if len(prefix)+len(candidates)<7:return
    for j,x in enumerate(candidates):
        yield from bases(prefix+[x],[y for y in candidates[j+1:] if orth(8,x,y)])

dist=Counter()
for B in bases([], [x for x in range(128) if x.bit_count()==4]):
    assert {x^y for x in B for y in B}==set([0]+B)
    dist[prob(8,B,3,False),prob(8,[0]+B,4)]+=1
print('bases',dist)
for d in range(2,6):
    m=2**d
    if d==5:break
    W=walsh(d)
    assert prob(m,W,d+1)==predicted(d)
W=walsh(4)
flip=sum(1<<j for j in range(0,16,4))
V=[x^flip if i<4 else x for i,x in enumerate(W)]
for B in (W,V):
    assert all(orth(16,x,y) for x,y in combinations(B,2))
    print('orthogonal',prob(16,B,5))
assert prob(16,V,5)<predicted(4)
print(count)
