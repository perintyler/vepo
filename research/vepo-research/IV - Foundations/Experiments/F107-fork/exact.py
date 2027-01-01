from fractions import Fraction as F
from math import prod
used=0
def charge(n):
    global used
    assert used+n<=90000
    used+=n
def log_bounds(b):
    # 1<=b<=2. Compute log b.
    assert 1<=b<=2
    y=(b-1)/(b+1)
    charge(28)
    lo=2*sum(y**j/j for j in range(1,56,2))
    return lo,lo+2*y**57/57/(1-y*y)
def sign(b):
    charge(80)
    x,y=log_bounds(F(2))
    a,d=log_bounds(b)
    correction=sum(1/(k*b**k*(2**(k+1)-1)) for k in range(1,81))
    low=2*x+a-correction-F(1,2**80)-b
    high=2*y+d-correction-b
    assert low*high>0
    return 1 if low>0 else -1
for b in (F(1),F(3,2),F(2)):
    print(b,sign(b))
lo,hi=F(3,2),F(2)
assert sign(lo)>0 and sign(hi)<0
for _ in range(48):
    mid=(lo+hi)/2
    if sign(mid)>0: lo=mid
    else: hi=mid
def survival(b):
    charge(64)
    return prod(1-1/(b*2**j) for j in range(1,65))
lower=(1-F(1,2**64))*survival(lo)/hi
upper=survival(hi)/lo
for title,a,b in [('leaf',lo,hi),('constant',lower,upper)]:
    scale=10**12
    print(title,a*scale//1,-((-b*scale)//1),'in units of',scale)
print('charged',used)
