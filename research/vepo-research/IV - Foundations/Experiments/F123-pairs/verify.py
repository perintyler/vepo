from fractions import Fraction as F
from math import log,exp,ceil,sqrt
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
for p in [F(1,2),F(1,3),F(1,12),F(1,1024)]:
    for n in range(1,600):
        charge(3)
        r=p*(n-1)
        k=max(1,ceil(r))
        lo=n*p*(k-r)/k
        hi=n*p*(1+r-k)/(k+1)
        assert min(lo,hi,1-lo-hi)>=0 and (hi==0 or k+1<=n)
        assert lo*k+hi*(k+1)==n*p
        assert lo*k*(k-1)+hi*k*(k+1)==n*(n-1)*p*p
        assert 1-lo-hi>=(1-2*p)/(n*p+2)
left,right=2.,3.
for _ in range(50):
    charge(1)
    q=(left+right)/2
    if exp(q)<8*(q-1):left=q
    else:right=q
a=1-1/q
rate=a*(1-a)
print(q,a,rate,1/rate)
def phi(x):
    return 2*x-x*x if x<=a else rate*(1+log(8*x*x/rate))
for i in range(220):
    for j in range(i,220):
        charge(1)
        x,y=i/125,j/125
        h=0. if not x else max(0.,log(2*x*y/rate))
        assert phi(x)+phi(y)-phi(x+y)<=rate*h+2*x*y*exp(-h)+1e-12
for J in (1,4,8,16,32,64):
    charge(4*J)
    T=3*J*log(2)+q
    h=[log(2*a*a/rate)+i*log(4) for i in range(J)]
    k=2**J
    C=T+sum(k/2**(i+1)*u for i,u in enumerate(h))
    var=1+sum(2**i*exp(-u) for i,u in enumerate(h))-k*exp(-T)
    print(J,C/k,var,k/(var*C))
print('charged',used)
