from fractions import Fraction as F
from math import ceil,log,exp,sqrt
units=0
def charge(k):
    global units
    assert units+k<=499000
    units+=k
for bits in (8,32,128,512,1024):
    N=2**bits
    h=F(1,32*N)
    mu=h/2
    # Maximum-slope target menu. Endpoints implement 2 max(t(1-x),(1-t)x).
    for i in (0,N//2,N-1):
        charge(12)
        t=F(1,4)+(2*i+1)/(16*F(N))
        p=1-t
        def f(x):return 2*max((1-p)*(1-x),p*x)
        assert (f(t+h)+f(t-h)-2*f(t))/4==mu
    for R in (1,2,3):
        charge(50*R)
        ls=[log(N)]
        while len(ls)<R:ls.insert(0,log(ls[0]))
        b=log(16*R)
        m=(4*N+4)//5
        cost=0
        risk=0.
        for j,x in enumerate(ls):
            cap=max(1,ceil(F(N)/F.from_float(ls[j+1]))) if j+1<R else 1
            # Require at most cap-1 false positives.
            z=sqrt(2*(b+log(N)-log(cap)))
            energy=ceil((z+sqrt(2*b))**2)+1
            cost+=m*energy
            risk+=exp(-(sqrt(energy)-z)**2/2)+exp(log(N)-log(cap)-z*z/2)
            m=min(m,cap)
        assert 0.8*(1-risk)>2/3 and m==1
        print(bits,R,'energy per candidate',round(cost/N,4),'success lower estimate',round(0.8*(1-risk),5))
print('with replay',2*units)
