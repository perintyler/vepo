from math import comb
from itertools import combinations_with_replacement as mono,product
from fractions import Fraction as Q
cap=sum(comb(k+2,2)**2*comb(6,3)*9 for k in [6,7])+sum(range(1,65))+64
assert cap<=380000
used=0
def charge(n=1):
    global used
    assert used+n<=cap
    used+=n
print('reserved',cap)
for k in [6,7]:
    blocks=[range(i*k//3,(i+1)*k//3) for i in range(3)]
    projections=list(mono(range(3),k))
    masks=set()
    for x,y,f in product(projections,projections,mono(range(4),3)):
        coarse=[]
        for a in blocks:
            valid=[]
            for b in blocks:
                charge()
                point=all(y[j]<f[x[i]] for i in a for j in b)
                extreme=(y[b[-1]]<f[x[a[0]]])
                assert point==extreme
                valid.append(point)
            assert sorted(valid,reverse=True)==valid
            coarse.append(sum(valid))
        assert sorted(coarse)==coarse
        masks.add(tuple(coarse))
    assert len(masks)==comb(6,3)
    print('projection',k,len(projections),len(masks))
for m in range(2,66):
    beta=1-Q(1,2**(m-1))
    gain=Q(0)
    for j in range(1,m):
        charge()
        gap=Q(1,2**(m-j))
        assert gain+1-gap==beta
        gain+=gap
    assert gain==beta
    charge()
    # time t=1..3n on A B C repeats, cutoffs separated by 4d occurrences
    d=m+1
    n=12*d
    # Report A_(6d) -> B_(6d+1), B_(6d) -> C_(6d).
    # A_(6d) and B_(6d+1) both absent for p, other two both present.
    a,c=2*d,10*d
    possible=[b for b in range(n+1) if (b<=6*d or a>=6*d) and (c<6*d or b>=6*d)]
    assert possible==[6*d]
    # At a dense alternative cut with w=5, A_(6d) is at least 4d
    # positions ahead, but B_(6d+1) must occur within 5.
    assert 6*d-a>5
print('checks',used)
assert used==cap
