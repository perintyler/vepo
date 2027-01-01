from math import exp,log,lgamma,factorial,fsum
used=0
def charge(n):
    global used
    assert used+n<=130000
    used+=n

def quantile(m,prob):
    lo,hi=0.,3*m+10
    charge(50*m)
    for _ in range(50):
        t=(lo+hi)/2
        v=1-exp(-t)*sum(t**j/factorial(j) for j in range(m))
        if v<prob:lo=t
        else:hi=t
    return hi

def test(m,t,N):
    charge(3*N)
    # Midpoint in r, one atom per interval with exact mean target u.
    d=t/N
    mass=0
    norm=0
    mean=0
    for i in range(N):
        # u/z, where z=t**m/m!
        ratio=(((i+1)/N)**m-(i/N)**m)/d
        mass+=ratio*d
        mean+=ratio*d*log(m/(t*ratio))
        r=t*(t*ratio/m)**(1/(m-1))
        norm+=ratio*exp(t-r)*exp(-(N-1-i)*d)*(1-exp(-d))
    assert abs(mass-1)<1e-10
    if N>1000:
        assert abs(mean-(m-1)/m)<.001
        assert abs(norm-1)<.001
    return norm,mean
for m in (2,3,4,8,16,32,64):
    t=quantile(m,.5)
    scale=t*exp(-lgamma(m+1)/m)
    x,y=test(m,t,32)
    u,v=test(m,t,2048)
    print(m,round(t,5),round(scale,7),round(x,7),round(u,7),round(v,7))
for m in (2,5,10):
    for target in (.01,.99):
        test(m,quantile(m,target),1024)
print('charged',used)
