from math import exp,expm1,log,log1p,factorial,prod,fsum
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
def V(m,z):
    charge(m)
    t=(factorial(m)*z)**(1/m)
    return 1-exp(-t)*sum(t**j/factorial(j) for j in range(m))
def menu(m,z,N):
    charge(4*N)
    d=(factorial(m)*z)**(1/m)/N
    targets=[z*((i+1)**m-i**m)/(N**m*d) for i in range(N)]
    assert abs(fsum(t*d for t in targets)-z)<1e-10
    value=fsum(exp(-d*(N-1-i))*(-expm1(-d))*V(m-1,u)
               for i,u in enumerate(targets))
    return value,d,targets
for m in (2,3,4,8):
    for z in (.2,1.,10.):
        optimum=V(m,z)
        values=[menu(m,z,n)[0] for n in (1,4,16,64,256)]
        assert all(a<=b+1e-12 for a,b in zip(values,values[1:]+[optimum]))
        if m==2: assert values[0]<=expm1(-z**.5)**2+1e-12
        print(m,z,round(optimum,9),round(values[0],7),round(values[-1],9))
b=1.6605614233975
kappa=.3063349126645
def buy(T,budget):
    j=int(T/(3*log(2)))
    assert j>=1
    charge(10*(j+1))
    costs=[log(b)]+[log(4-4/(b*2**i)) for i in range(1,j)]
    stem=T-sum(costs)
    assert stem>0
    total=stem+sum(2**(j-i)*x for i,x in enumerate(costs))
    z=1
    for x in costs:
        child=z*exp(-x)
        z=child*(2-child)
    copies=int(budget/total)
    assert copies*total<=budget*(1+1e-14)
    return copies*(-log1p(-z*exp(-stem)))
for T in (32,64,100):
    for n in (4,16,48):
        z=1
        value,d,targets=menu(2,z,n)
        per=exp(T/2)/kappa
        prob=0
        decline=1
        for u in reversed(targets):
            length=T/2+log(u)
            w=buy(length,per*d*u)
            final=buy(T-length,per)
            prob+=decline*expm1(-w)*expm1(-final)
            decline*=exp(-w)
        print('trees',T,n,round(prob,10),round(value,10))
        if T==100:assert abs(prob-value)<1e-6
print('charged',used)
