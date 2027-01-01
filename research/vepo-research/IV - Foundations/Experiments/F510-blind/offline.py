from math import exp,log,lgamma,fsum
units=0
def charge(u):
    global units
    assert units+u<=600000
    units+=u
def gate(n,k,x):
    if k==0:
        return 1.
    if x==1:
        return float(n>=9)
    t=k*n
    charge(1+t)
    p=(1+x)/2
    # inclusive threshold via integer squares
    def mass(i):
        return exp(lgamma(t+1)-lgamma(i+1)-lgamma(t-i+1)+i*log(p)+(t-i)*log(1-p))
    return min(1.,fsum(mass(i) for i in range(t+1) if (2*i-t)**2>=9*k*k*n))
for K in range(2,13):
    N=1<<K
    p=1/N
    Z=sum(2**(-i)+K*K/N for i in range(1,K+1))
    m=[]
    for j in range(18):
        x=(j/16 if j<17 else p**.5)
        a=x*x
        last=u=v=c=0
        for i in range(1,K+1):
            charge(1)
            n=1<<i
            k=K-i
            q=(1/n+K*K/N)/Z
            t=n*(k+1)+(n//2*(k+1) if i>1 else 0)
            assert 2*t<=3*N
            c+=q*t
            g=gate(n,k,x)
            if n*a<=.25:
                assert g<=2*2**(-4*k)+1e-10
            d=g*(1-last)+last*(1-g)
            v+=d*(2+4*(n-2)*a+(n-2)*(n-3)*a*a)/(n*(n-1)*q)
            u+=a*(g-last)
            last=g
        assert abs(u-a)<1e-12 and v<=3000*(a+1/(N*K*K)) and c<=6*K*K
        m.append((a,v))
    worst=0
    for a,v in m:
        for b,w in m:
            charge(1)
            if a<=p<=b and a<b:
                worst=max(worst,c*((v*(b-p)+w*(p-a))/(b-a)-p*p))
    print(N,*(round(y,6) for y in (c/K**2,m[0][1]*N*K*K,worst*N/K**2)))
print('units',units)
