from fractions import Fraction as F
from math import comb,log,sqrt
unit=0
def charge(n=1):
    global unit
    assert unit+n<=750000
    unit+=n

def regret(k,wrong_zero,wrong_one):
    numerator=F(0)
    charge(k+1)
    for h in range(k+1):
        numerator+=comb(k,h)*min(3**(k-h)*wrong_zero,3**h*wrong_one)
    return numerator/(2*4**k)
# F481 at a=13/96, c=35/96, two affected sites
U=F(35,192)
V=F(13,192)
q=F(1,6)
loss=(4*(U+V)+q,4*(U-V)-q)
assert loss[0]==4*loss[1]
risks=[regret(k,*loss) for k in range(513)]
assert risks[0]==risks[1]>risks[2]
print('leading two-policy regrets',risks[:4])
for k in range(1,50,2):
    assert regret(k,1,1)==regret(k+1,1,1)>regret(k+2,1,1)
I=-log(sqrt(3)/2)
D=log(3)/2
for j in (4,8,12,16,20,24,28,32,36):
    n=2**j
    T=2*log(n)
    charge(len(risks))
    total,k=min((n*n*v+k,k) for k,v in enumerate(risks))
    assert total<len(risks)
    # Wait until the absolute vote margin reaches b.
    b=1
    while 3**b<n*n:b+=1
    charge(b)
    error=F(1,1+3**b)
    sample=2*b*(1-2*error)
    sequential=sample+n*n*sum(loss)*error/2
    print(j,k,round(k-(T-.5*log(T))/I,3),round(float(total),4),
          b,round(float(sequential),4),round(float(sequential)-T/D,4))
print('charged incl replay',2*unit)
