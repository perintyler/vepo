from math import exp, log, log1p, prod
used=0
def charge(n):
    global used
    assert used+n<=130000
    used+=n
def solve(T,tau):
    best=(-log1p(-exp(-T))/(T+tau),0,0.)
    for j in range(1,2+int(T/log(2))):
        k=2**j
        def val(b):
            charge(2*j)
            a=[log(b)]+[log(4-4/(2**i*b)) for i in range(1,j)]
            stem=T-sum(a)
            c=T+tau*k+sum((k/2**i-1)*x for i,x in enumerate(a))
            P=prod(1-1/(b*2**i) for i in range(1,j))
            A=exp(T)*b/P-k*b+1
            deriv=exp(T)/P*(1-sum(1/(2**i*b-1) for i in range(1,j)))-k
            if stem < -1e-10: return (stem,deriv,None,None)
            z=1.
            for x in a:
                u=z*exp(-x)
                z=u*(2-u)
            w=-log1p(-z*exp(-stem))
            assert abs(w-log1p((k*b-1)/A))<2e-11
            return stem,deriv,A*w-c,w/c
        if val(1.)[0]<=0:break
        def first(lo,hi,column):
            for _ in range(48):
                mid=(lo+hi)/2
                if val(mid)[column]*(1 if column else -1)<0:lo=mid
                else:hi=mid
            return lo
        high=first(1.,exp(T),0)
        low=first(1.,high,1)
        for b in (1.,high,first(low,high,2)):
            best=max(best,(val(b)[3],j,b))
    return best
def dp(T,tau,h,N):
    # budget in ticks. For chosen cases tau multiple of mesh.
    mesh=T/h
    fee=round(tau/mesh)
    assert abs(fee*mesh-tau)<1e-10
    p=exp(-mesh)
    prev=[float(i<fee) for i in range(N+1)]
    for level in range(1,h+1):
        fail=[1.]*(N+1)
        for i in range(level+fee,N+1):
            charge(i-level-fee+1)
            fail[i]=min((1-p+p*prev[j-1])*fail[i-j] for j in range(level+fee,i+1))
        prev=fail
    return max(-log(x)/(i*mesh) for i,x in enumerate(prev) if i)
for T,tau in [(.25,0.),(1.,0.),(2.,0.),(2.,1.),(3.,1.5),(4.,0.),(6.,0.),(8.,4.)]:
    w,j,b=solve(T,tau)
    alt=dp(T,tau,8,38)
    assert alt<=w+1e-12
    print(T,tau,2**j,round(b,6),round(w,10),round(alt,10))
print('charged',used)
