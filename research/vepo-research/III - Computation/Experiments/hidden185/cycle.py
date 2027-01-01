from fractions import Fraction as F
from itertools import product
def test(X,Y,P):
    # First choice per row is symmetric between the two possible visits
    # After a live singleton, probe the other endpoint on the remaining row.
    # Buy the missing class by repeat only when that second gate is dead.
    d=X+Y-P
    a=P-max(X,Y)
    if not d and not a:return
    r=F(d,d+2*a)
    val=r*a
    expected=F(0)
    for L in range(4):
        avg=F(0)
        for i,pack in product(range(2),range(2)):
            prob=(r if pack else 1-r)/2
            if L>>i&1:
                if pack:c=P+(min(X,Y) if L>>(1-i)&1 else 0)
                else:c=X+Y
            else:c=P if L else 0
            optimum=(X+Y if L==3 else (P if L else 0))
            avg+=prob*(c-optimum)
        assert avg==(val if L else 0)
        expected+=avg*(r if L==3 else ((1-r)/2 if L else 0))
    assert expected==val and (1-r)*d/2==val
    return val
for x,y in product(range(10),repeat=2):
    for p in range(max(x,y),x+y+1):test(x,y,p)
print('AC',test(330,389,532))

