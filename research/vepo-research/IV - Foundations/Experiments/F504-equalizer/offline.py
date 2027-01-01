from decimal import Decimal as D,getcontext
from math import comb
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n
def prob(n,s):
    if n<abs(s) or (s+n)%2:return D(0)
    return D(comb(n,(n+s)//2))/2**n

def test(H,precision):
    getcontext().prec=precision
    eps=D('1e-25')
    f={0:D(0)}
    means={0:D(0)}
    log=[]
    for h in range(2,H+1,2):
        charge(12*(h+1)**3//3)
        q=2*prob(h,h)
        a=sum(prob(h,s)*f[abs(s)] for s in range(-h+2,h,2))
        b=sum(prob(h,s)*f[abs(s)]**2 for s in range(-h+2,h,2))
        delta=(D(h)-b+a*a/(1-q))/(q*(1-q))
        if delta<0:
            log.append((h,'complex',float(delta)))
            break
        f[h]=a/(1-q)+delta.sqrt()
        means[h]=a+q*f[h]
        c=(f[h]-means[h])/(h*h-h)
        # upper fitness in unnormalized pair convention
        inner=sum(prob(h,s)*f[abs(s)]*(s*s-h)/2 for s in range(-h,h+1,2))
        bound=(D(comb(h,2))/inner)**2
        p={}
        slack=[]
        for t in range(2,h,2):
            s=h-t
            denom=f[s]-means[s]
            residue=prob(h,s)*(f[s]-means[h]-c*(s*s-h))
            residue-=sum(w*prob(h-u,s)*(f[s]-means[h-u]) for u,w in p.items())
            limit=prob(t,0)-sum(w*prob(t-u,0) for u,w in p.items())
            p[t]=residue/(prob(s,s)*denom)
            slack.extend([p[t],limit-p[t]])
        gaps=[]
        for t in range(1,h):
            r=h-t
            for s in range(1+(t+1)%2,t+1,2):
                mu=sum(prob(r,x)*f[abs(x+s)] for x in range(-r,r+1,2))
                v=sum(prob(r,x)*(f[abs(x+s)]-mu)**2 for x in range(-r,r+1,2))
                gaps.append((v-r,t,s))
        assert abs(prob(h,0)*(f[0]-means[h]+c*h)
                   -sum(w*prob(h-u,0)*(f[0]-means[h-u]) for u,w in p.items()))<eps
        gap=min(gaps)
        log.append((h,round(float(f[h]),8),round(float(bound),8),round(float(min(slack,default=1)),9),
                    round(float(gap[0]),7),gap[1:]))
    return log

a=test(32,80)
for row in a:print(*row)
print('charged incl replay',2*used)
