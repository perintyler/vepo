from math import exp,expm1,log,log1p,prod
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k

def test(L,delta,p):
    charge(12*L)
    n=L**3
    q=2*p*(1-p)
    t=1+delta/L
    c=t/q
    rate=-log1p(-c/n)
    A=(n-1)*rate/(1-rate)
    pi=(1-p,p)
    g=A*q
    u=[1.,1.]
    envelope=1.
    for j in range(1,L+1):
        weighted=sum(pi[b]*u[1-b] for b in range(2))
        u=[-expm1((n-1)*sum(log1p(expm1(-rate*pi[b]*pi[h])*u[1-h]) for h in range(2))) for b in range(2)]
        weighted2=sum(pi[b]*u[1-b] for b in range(2))
        assert weighted2<=-expm1(-g*weighted)+1e-12
        envelope=-expm1(-g*envelope)
        assert weighted2<=envelope+1e-12
        assert envelope<=2*max(1,g**j)/j+1e-12
    short=sum(t**j/(q*n) for j in range(1,2*L))
    pair=short+sum(u)**2
    cycle=0.
    isolation=0.
    falling=1.
    for j in range(1,L+1):
        falling*=(n-j+1)/n
        if j>=3:
            mean=falling*t**j/(2*j)
            cycle+=mean
            isolation+=mean*max(0.,1-j*j*L*max(1,t**L)/(q*n))
    tilt=1-2/L
    high=.5*(-log1p(-tilt)-tilt-tilt**2/2)
    high+=(n-1)*(t-tilt)/(2*q)*min(1,pair)
    assert isolation<=high
    return tuple(round(x,5) for x in [L*sum(u),pair*L*L,
                 isolation-log(n)/6,cycle-log(n)/6,high-log(n)/6])

for p in (.5,.1):
    for delta in (-1,0,1):
        for L in (8,32,128,512,2048,4096):
            print(p,delta,L,test(L,delta,p))
print('charged incl replay',units*2)
