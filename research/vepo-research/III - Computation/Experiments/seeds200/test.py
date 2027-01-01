import math,itertools,sys
from math import exp,log,comb,factorial
print(sys.version)
checks=orders=0
def H(c,y,a,r):
    global checks
    checks+=1
    assert checks<=2000000
    return (1-r+(y-1)*exp(-c*y))/(r*(1-a)+a*y)
def peak(c,a,r):
    lo,hi=1,1+1/c
    for _ in range(52):
        y=(lo+hi)/2
        if exp(-c*y)*(1-c*(y-1))>a*H(c,y,a,r):lo=y
        else:hi=y
    return y,H(c,y,a,r)
def solve(a,r):
    h=(1-r)/(r*(1-a)+a)
    k=-log(a*h) if a*h else math.inf
    if h>=k:return k,h,1
    lo,hi=0,min(k,1+1/r)
    for _ in range(50):
        c=(lo+hi)/2
        y,M=peak(c,a,r)
        if M>c:lo=c
        else:hi=c
    assert abs(M-c)<1e-9
    return c,M,y
for a in [0,.1,.5,.95]:
    for r in [1,.7,.5,.25,.05,.001]:
        c,M,y=solve(a,r)
        print('alpha rho c ratio worst_y',a,r,c,1+(1-a)*M,y)
        assert c<=M+1e-9
        for j in range(2101):
            z=r*exp(j/100)
            assert H(c,z,a,r)<=M+1e-9
# w in integer tickets. For a single class with S seed tickets,
# each ticket has rate 1/B. Sort iid tickets then take independent
# binomial prefix. At a first seed we stop, otherwise pay native.
for w,k,B,a in [([1,2,1,3],2,3,0),([1,1,2,2,2],2,4,.5),
                  ([1,1,1,1,1,1,1,1],1,1,.2),([2,3,1],3,9,.4),
                  ([4,1,1,1],1,2,.1),([1,2,2,1,2],1,3,.95)]:
    N=sum(w); S=sum(w[:k]); r=S/N
    c,M,_=solve(a,r)
    p=1-exp(-c/B)
    probs=[comb(N,i)*p**i*(1-p)**(N-i) for i in range(N+1)]
    tickets=[i for i,x in enumerate(w) for _ in range(x)]
    native=N/(1-a)
    byprefix=[0]*(N+1)
    orders+=factorial(N)
    assert orders<=1000000
    for perm in itertools.permutations(tickets):
        seen=set(); success=False
        byprefix[0]+=native
        for j,i in enumerate(perm,1):
            if not success:
                seen.add(i)
                success=i<k
            byprefix[j]+=len(seen)*B+native-(N if success else 0)
    actual=sum(x*y for x,y in zip(byprefix,probs))/factorial(N)
    direct=native+(B-N)*(1-exp(-S*c/B))+B*sum(x/(S+x)*(1-exp(-(S+x)*c/B)) for x in w[k:])
    assert math.isclose(actual,direct,abs_tol=1e-8)
    ratio=actual/(native-max(N-B,0))
    assert ratio<=1+(1-a)*M+1e-8
    print('w seedCount B alpha observed formula ratio',w,k,B,a,actual,direct,ratio)
print('orders',orders,'checks',checks)
