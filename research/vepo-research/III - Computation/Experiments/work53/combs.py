from math import ceil,log,sqrt
from fractions import Fraction
from itertools import product
left=80000
def pay(n):
    global left
    if n>left:raise RuntimeError
    left-=n
for d in range(1,11):
    totals=[]
    for correct in product(range(2),repeat=d-1):
        pay(2*d)
        misses=0
        height=0
        for hit in correct:
            height=max(height,misses+hit)
            misses+=1-hit
        height=max(height,misses+1)
        assert height==1+correct.count(0)
        totals.append(height+1)
    assert Fraction(sum(totals),len(totals))==Fraction(d+3,2)
    for p in range(1,d+3):
        pay(3*d+1)
        target=max(Fraction(1+h,1+ceil(h/p)) for h in range(d+1))
        for count in range(1,2*d+1):
            top=min(count,1+d+(count-d-1)//p)
            assert Fraction(top,1+ceil((count-1)/p))<=target
        if p==3:print(d,p,target,Fraction(sum(totals),2*len(totals)))
print('d 256 uniform s=2 upper ratio',(1+128+sqrt(256*log(1+256+256*255//2)/2))/3,'comb',259/4)
print('charged',80000-left)
