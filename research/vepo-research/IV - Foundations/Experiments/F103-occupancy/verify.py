from math import log,lgamma,pi,exp,sqrt,fsum
used=0
def reserve(s):
    global used
    assert used+s<=135000
    used+=s
def logp(n,k):
    return lgamma(n+1)-lgamma(k+1)-lgamma(n+1-k)-n*log(2)
def evaluate(s,z):
    mu=s/(2*(1-z))
    var=s*(1-(s+1)*z)/(4*(1-z)**2)
    sd=sqrt(var)
    reserve(s)
    grid=[((k-mu)/sd,logp(s,k)) for k in range(1,s+1)]
    a=4*sd*(mu-s/2)/s
    b=-.5+2*var/s
    for step in range(15):
        reserve(s)
        logs=[l+a*x+b*x*x for x,l in grid]
        shift=max(logs)
        w=[exp(t-shift) for t in logs]
        mass=fsum(w)
        m,v,y,u=[fsum(p*x**i for p,(x,_) in zip(w,grid))/mass for i in range(1,5)]
        if abs(m)+abs(v-1)<1e-10:break
        xx=v-m*m
        xy=y-m*v
        yy=u-v*v
        det=xx*yy-xy**2
        a-=(yy*m-xy*(v-1))/det
        b-=(xx*(v-1)-xy*m)/det
    else:raise ArithmeticError((s,z))
    rate=z*(log(z)+s*log(2))+(1-z)*(log(1-z)+b-log(mass)-shift)
    third=(1-z)*fsum(p*(k/s)*((k-1)/(s-1))*((k-2)/(s-2))
                    for k,p in enumerate(w,1))/mass
    assert third<=1/8+1e-10
    return rate,third

for s in (31,32,127,128,511,512,2047,2048):
    for theta in (.5,.9):
        rate,third=evaluate(s,theta/s)
        target=theta*log(2)+(-theta-log(1-theta))/2
        print(s,theta,round(rate,6),round(target,6),round(third,7))
    rate,third=evaluate(s,(1-5/s)/s)
    print(s,'inner',round(rate-.5*log(pi*s/2),6))
    z=1/(s+1+s%2*0+(1-s%2))
    laws={0:z}
    if s%2:laws[(s+1)//2]=1-z
    else:laws.update({s//2:0.5,s//2+1:.5-z})
    endpoint=sum(p*(log(p)-logp(s,k)) for k,p in laws.items())
    print(s,'end',round(endpoint-.5*log(pi*s/2),6))
print('charged',used)
