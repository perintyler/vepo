from fractions import Fraction as F
def design(T):
    p={}
    left=1
    for s in range(1,T+1):
        p[s]=min(left,F(1,T-s)) if s<T else left
        left-=p[s]
        if not left: break
    z=max(p)
    U=T-z
    cdf=[0]+[min(1,F(U,T-s)) for s in range(1,T)]+[1]
    q=[cdf[x+1]-cdf[x] for x in range(T)]
    assert sum(p.values())==sum(q)==1
    def fee(s,x): return (s if s>x else T)-x
    val=sum(s*v for s,v in p.items())
    assert max(sum(v*fee(s,x) for s,v in p.items()) for x in range(T))==val
    assert min(sum(v*fee(s,x) for x,v in enumerate(q)) for s in range(T+1))==val
    return p,val
def reads(n,s,T,a,b):
    # a,b depths, n encodes absence
    for h in (s,T):
        high,low=a<h,b<h
        if high and low: return 2*h
        if high or low: return 2*h+(n-min(a,b)-h)
    return 2*T+2*(n-2*T)
fixtures=[(8,3),(16,7),(24,10),(40,17)]
units=sum(2*T*(T+1) for T in range(1,61))+sum(4*(n+1)**2*T for n,T in fixtures)
assert units<=750000
D={T:design(T) for T in range(1,61)}
for n,T in fixtures:
    p,val=D[T]
    worst=max(sum(v*reads(n,s,T,a,b) for s,v in p.items())
              for a in range(n+1) for b in range(n+1))
    assert worst==n+max(n-2*T,val)
    print(n,T,max(p),worst,float(worst),n+(n+4)//5)
for n in (10,20,50,100,120):
    price,t=min((max(n-2*T,D[T][1]),T) for T in range(1,n//2+1))
    print('best fixed',n,t,float(price),float(price/n))
print('units',units)
