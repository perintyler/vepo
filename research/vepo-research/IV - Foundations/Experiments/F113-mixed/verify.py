from math import exp,expm1,log,log1p,factorial,prod,fsum
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
b=1.6605614233975
k=.3063349126645
t=2**.5
F=1-(1+t)*exp(-t)
print('baseline',F)
for J in (1,4,16,32,64):
    x,y=1.,1-(1-1/b)**2
    for j in range(1,J):
        charge(2)
        r=1/(4-4/(2**j*b))
        x,y=r*x*(2-r*x),r*y*(2-r*y)
    rho=x/y-1
    delta=exp(-t)/b*(t+expm1(-rho*t)/rho)
    print('limit candidate',J,rho,F+delta)
lo,hi=0.01,1.
for _ in range(52):
    charge(1)
    x=(lo+hi)/2
    if 1+x*x-2*log(x)>1/k:lo=x
    else:hi=x
lam=1/hi+hi
N=12000
charge(N)
upper=lam/N*sum(exp(-u)*(-expm1(-min(1/u,lam-u))) for u in
                ((i+.5)*lam/N for i in range(N)))
print('relaxation',lam,upper)
def buy(T,budget):
    j=int(T/(3*log(2)))
    assert j>=1
    charge(10*(j+1))
    costs=[log(b)]+[log(4-4/(b*2**i)) for i in range(1,j)]
    stem=T-sum(costs)
    assert stem>0
    total=stem+sum(2**(j-i)*x for i,x in enumerate(costs))
    copies=int(budget/total)
    assert copies*total<=budget*(1+1e-12)
    def rate(drop):
        x=1
        for h in costs[drop:]:
            y=exp(-h)*x
            x=y*(2-y)
        return -copies*log1p(-exp(-stem)*x)
    return rate(0),rate(1)
for T in (32,64,96):
    n=24
    W=exp(T/2)/k
    samples=[]
    for i in range(n):
        u=(i+.5)*t/n
        length=T/2+log(u)
        h,h2=buy(length,W*u*t/n)
        assert h2>=h
        samples.extend([(length,h),(length-log(b),h2-h)])
    for mixed in (False,True):
        value=0
        remaining=1
        for length,jump in sorted(samples if mixed else samples[::2],reverse=True):
            final,_=buy(T-length,W)
            value+=remaining*expm1(-jump)*expm1(-final)
            remaining*=exp(-jump)
        print('actual',T,mixed,value)
        if mixed and T>=64: assert value>F
print('charged',used)
