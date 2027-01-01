from math import log,fsum,prod,sqrt
from itertools import product
from collections import defaultdict
a=(sqrt(5)-1)/2
eps=1e-9
def div(q,p):
    return fsum(v*log(v/w) for v,w in zip(q,p) if v)
def ent(q,f):
    z=sum(x*y for x,y in zip(q,f))
    return fsum(x*y*log(y/z) for x,y in zip(q,f) if x*y)
def test(words,p,q):
    n=len(words[0])
    def kl(ref,f):
        b=defaultdict(float)
        c=defaultdict(float)
        for x,y,v in zip(words,ref,q):
            t=f(x)
            b[t]+=y
            c[t]+=v
        return div(c.values(),b.values())
    def path(x,i):
        out=[x[i]]
        if x[i]:
            for j in range(1,n):
                out.append(x[(i+j)%n])
                if out[-1]: break
        return tuple(out)
    def source(m):
        return [prod(m[i][b] for i,b in enumerate(x)) for x in words]
    def S(m):
        return sum(kl(m,lambda x:path(x,i)) for i in range(n))
    mu=source(p)
    marg=[]
    B=G=U=V=Y=0.
    for i in range(n):
        t=[fsum(y for x,y in zip(words,q) if x[i]==b) for b in (0,1)]
        u=[fsum(y for x,y in zip(words,q) if x[i]==b and sum(x)>b)/r if r else 0. for b,r in enumerate(t)]
        marg.append(t)
        B+=div(t,p[i])
        G+=sum(r*(1-z)*log(v/r) for r,z,v in zip(t,u,p[i]) if r)
        U+=ent(t,u)
        V+=ent(t,[2-z for z in u])
        Y+=ent(t,[1+a-z for z in u])
    D=div(q,mu)
    T=div(q,source(marg))
    X=S(mu)-2*D
    X0=S(source(marg))-2*T
    assert abs(B+T-D)<eps and abs(X-X0-G)<eps
    assert U<=X0+2*T+eps and X0<=-V+eps
    assert G-a*B<=Y+eps
    assert Y-V<=a/2*(U+V)+eps and X<=a*D+eps
    assert X<=T+log(2+2*sqrt(max(B,0))+B)+eps
    return 1+X/(2*D)
charge=sum(5*(10*n*n+20*n)*(1<<n) for n in range(2,7))+2000
assert charge<350000
print('charge',charge)
for n in range(2,7):
    words=list(product((0,1),repeat=n))
    p=[(1-z,z) for z in [(i+2)/(n+3) for i in range(n)]]
    cases=[[1]*len(words),[int(sum(x)==1) for x in words],[int(sum(x)==0) for x in words],
           [2+sum((i+1)*v for i,v in enumerate(x))**2 for x in words],
           [9*n if sum(x)==0 else 91 if sum(x)==1 else 0 for x in words]]
    print(n,[round(test(words,p,[v/sum(w) for v in w]),6) for w in cases])
    if n==3:
        print('fair',test(words,[(.5,.5)]*3,[.25 if sum(x)<=1 else 0 for x in words]))
