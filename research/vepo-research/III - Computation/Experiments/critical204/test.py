import math,sys
from math import exp,log,expm1,sqrt,log1p
print(sys.version)
def root(f,l,h):
    assert f(l)<0<f(h)
    for _ in range(60):
        x=(l+h)/2
        if f(x)<0:l=x
        else:h=x
    return x
p=root(lambda x:x-2*(1-x)**3,0,1)
C=1+p
a=root(lambda x:C-x*expm1(1/x),1,3)
k=1+(1/a-1)*exp(1/a)
w=1/(1+6*(1-p)**2)
E=4/3*(1-(1-p)**1.5)**2
D=w*E
print('p a k w E D',p,a,k,w,E,D)
cells=0
for b in [-1,0,1]:
    y=(b+sqrt(b*b+4*D/k))/2
    L=D/y
    lam=D/(D+k*y*y)
    print('b y scaled lambda',b,y,L,lam)
    assert abs(k*(y-b)-L)<1e-14
    for T in [100,10000,1000000,100000000]:
        R=math.floor(a*T+b*sqrt(T))
        J=round(y*sqrt(T))
        G=R-J-2
        u=p+D/J
        mesh=[0]+[1-(1-(1-(1-u)**1.5)*j/J)**(2/3) for j in range(1,J+1)]
        d=(T+2*log(T)+log(u))/G
        bulk=expm1(d)/d+exp(d)/T**2
        def cost(m):
            global cells
            cells+=J
            assert cells<=2000000
            return math.fsum(m*(z-x)*exp((m-1)*log1p(-x)) for x,z in zip(mesh,mesh[1:]))+m*(1-u)**m
        heavy=cost(3)
        others=max(cost(m) for m in range(1,23) if m!=3)
        loss=heavy-1-2*(1-u)**3
        assert loss*J+1e-10>=4/3*(1-(1-u)**1.5)**2
        uniform=3*u*u-1.5*u**3+.5*u**3/J
        assert loss*J<=uniform+1e-8
        print('T J scaled-bulk scaled-heavy scaled-fail other meshCoeff uniformCoeff',T,J,(bulk-C)*sqrt(T),(heavy-C)*sqrt(T),(u-p)*sqrt(T),others,loss*J,uniform)
print('cells',cells)
