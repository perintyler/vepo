from fractions import Fraction as Q
from math import comb, exp, lgamma
charge=0

def test(b,q,p):
    global charge
    u=v=Q(1)
    x=(1-q)**b
    y=(1-p)**b
    for j in range(b+1):
        charge+=10
        assert charge<205000
        if u+v-x-y <= 1:
            a=(1-u-v+x+y)/(x+y)
            assert 0<=a<=1
            val=u-x+a*x
            assert val==1-v+y-a*y
            return val,j,a
        u-=x
        v-=y
        x*=Q(b-j,j+1)*q/(1-q)
        y*=Q(b-j,j+1)*p/(1-p)
    raise AssertionError

def poisson(t,r):
    x=exp(-r*t)
    y=exp(-t)
    u=v=1.
    for i in range(1000):
        if u+v-x-y<=1:
            return u-x+(1-u-v+x+y)*x/(x+y)
        u-=x
        v-=y
        x*=r*t/(i+1)
        y*=t/(i+1)
    raise AssertionError

for n,p in [(10,Q(1,32)),(9,Q(1,128)),(8,Q(1,128)),(7,Q(3,256)),(7,Q(5,512))]:
    q=Q(1,2**n)
    theta=(p-q)/(1-q)
    for ell in range(1,n):
        a=2**ell
        z=1+theta*(a-1)
        h=a*p/z
        assert h-a*q==a*(p-q)*(1-a*q)/(1-q)/z
        assert 0<=a*p-h<=2*a*a*p*(p-q)
        charge+=5
    lo=0
    hi=1
    while test(hi,q,p)[0]>Q(1,4):
        lo,hi=hi,hi*2
    while hi-lo>1:
        mid=(hi+lo)//2
        if test(mid,q,p)[0]>Q(1,4):
            lo=mid
        else:
            hi=mid
    assert test(hi,q,p)[0]<=Q(1,4)<test(lo,q,p)[0]
    L,H=0.,float(hi*p*2)
    for _ in range(40):
        charge+=100
        assert charge<210000
        t=(L+H)/2
        if poisson(t,float(q/p))>0.25:
            L=t
        else:
            H=t
    assert abs(poisson(H,float(q/p))-0.25)<1e-8
    print(n,p,'B',hi,'exact scaled',float(hi*p),'poisson estimate',round(H,6),'Gaussian scale',round(float(hi*(p-q)**2/p),5))
print('charged',charge)
