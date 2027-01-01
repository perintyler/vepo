from math import exp,log,prod,cosh,sqrt,expm1
used=0
def charge(n):
    global used
    assert used+n<=130000
    used+=n
def L(b):
    charge(64)
    return sum(2**-j*log(b*2**j-1) for j in range(1,65))
def G(b,d):
    charge(64*3)
    q=1/b
    V=[2*q-q*q,2*q*cosh(d)-q*q,q*exp(-d)]
    for j in range(1,65):
        r=1/(4-4*q/2**j)
        V=[r*x*(2-r*x) for x in V]
    a,c=V[1]/V[0],V[2]/V[0]
    return exp(-d)*(a-c)+exp(d)*c,a,c
t=sqrt(2)
for price in (.01,.1,1.,4.,16.,64.,100.,1e3,1e4,1e5,1e6):
    lo,hi=1.6605614233975,2*price+4
    for _ in range(55):
        m=(lo+hi)/2
        if m-L(m)<price:lo=m
        else:hi=m
    b=(lo+hi)/2
    charge(64)
    k=prod(1-1/(2**j*b) for j in range(1,65))/b
    d=min(log(2),log(b)/2)
    gain,a,c=G(b,d)
    assert gain>1 and c>0 and a>c
    assert G(b,1e-3)[0]>1
    density=.5/((a-c)*exp(d)+c*exp(-d))
    saving=(gain-1)*density*((t/3)**2-(t/4)**2)/2
    h=saving/(1-saving)
    delta=exp(-t)*(t+expm1(-h*t)/h)
    assert 0<delta<1
    r=log(price+1)
    for _ in range(50):
        charge(1)
        r=log(price+r+1)
    up=exp(-t)*((t+1)*(t+2)/price+1/(k*(price+r+1))-1)
    if price>=100:
        assert delta<up and (t+1)/(t+2)<price/(price+r+1)
    print(price,round(d,4),round(price*(gain-1),8),round(price*delta,8),round(price*up,8))
print('charged',used)
