from fractions import Fraction as Q
from math import comb,log
v=Q(31,40)
used=0
def charge(n):
    global used
    assert used+n<=140000
    used+=n
def ln(x):
    assert Q(1,2)<=x<=1
    charge(12)
    u=(1-x)/(1+x)
    upper=-2*sum(u**j/j for j in range(1,24,2))
    return upper-2*u**25/(25*(1-u*u)),upper
def m(x):
    return (1+8*x)/9,(1+2*x)/3,(5+4*x*x)/9
def slope(x,w):
    a,b,c=w
    return a*8*x/(1+8*x)+b*2*x/(1+2*x)+c*8*x*x/(5+4*x*x)
def H(x,w,upper):
    return -sum(y*ln(z)[int(not upper)] for y,z in zip(w,m(x)))
for w in ((6,2,0),(4,0,4),(7,0,0)):
    w=[Q(j,8) for j in w]
    lo,hi=Q(1,2),Q(1)
    assert slope(lo,w)<v<slope(hi,w)
    for i in range(24):
        charge(1)
        x=(lo+hi)/2
        if slope(x,w)<v:lo=x
        else:hi=x
    upper=H(lo,w,True)+v*ln(hi)[1]
    lower=H(hi,w,False)+v*ln(lo)[0]
    print(float(lower),float(upper))
    assert upper<Q(1215,100000)
z=Q(818*898,10**6)
x,y=Q(818,1000)**2,Q(898,1000)**2
bound=(v*ln(z)[0]+H(z,[Q(1,2),0,0],False)+
       H(x,[Q(1,8),Q(1,8),0],False)+H(y,[0,0,Q(1,4)],False))
print('adaptive lower',float(bound))
assert bound>Q(124,10000)
for n in [40,80,120,160]:
    # First n/2 A. All distributions scaled to denominator 9 per wave.
    k=n//4
    target=int(n*v)
    def coin(count,a):
        return [comb(count,i)*a**i*(9-a)**(count-i) for i in range(count+1)]
    def cdf(vec):
        out=[0]
        for v1 in vec:out.append(out[-1]+v1)
        return out
    charge(20*n+(k+1)**2)
    prefix=coin(2*k,8)
    mix=[0]*(2*k+1)
    for i,p in enumerate(coin(k,8)):
        for j,q in enumerate(coin(k,6)):
            mix[i+j]+=p*q
    short=cdf(mix)
    long=cdf(coin(2*k,4))
    U,V,W=0,0,0
    for j,p in enumerate(prefix):
        t=target-j
        a,b=short[min(t,2*k+1)],long[(t+1)//2]
        U+=p*a
        V+=p*b
        W+=p*(a if m(x)[0]**k*m(x)[1]**k*y**t<=m(y)[2]**(2*k)*x**t else b)
    print(n,*[round(q/9**n,9) for q in (U,V,W)])
    assert W<min(U,V)
print('charged',used)
