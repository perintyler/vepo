from math import exp, log, log1p, prod, floor
from random import Random
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
def L(b):
    charge(64)
    return sum(2**-j*log(b*2**j-1) for j in range(1,65))
def P(b):
    charge(64)
    return prod(1-2**-j/b for j in range(1,65))
for b in [1.6605614233975,1.8,2,3,8,64,4096,1e8]:
    q,p=L(b),P(b)
    price=max(0,b-q)
    for j in range(40):
        u=1.7**j
        assert P(u)<=(L(u)+price)*p/b+2e-12
    print('trade',b,round(q,6),round(p,7),round(p/b,8),round((1-p)*exp(q),6))
def audit(T,heights,M):
    charge(10*len(heights))
    p=exp(-T)
    def r(x):return -log1p(-x*p)/p
    def psi(x):return 2*log((M+1)*x/(M+x))
    st=[1.]*(len(heights)+1)
    m=len(st)
    loss=0
    for h,i,j in heights:
        x,y=st.pop(i),st.pop(j)
        z=x+y-x*y*exp(-h)
        assert min(x,y)>=1-1e-12 and max(x,y)<=exp(h)+1e-10
        a,b=min(x,4*M),min(y,4*M)
        assert r(x)+r(y)-r(z)+1e-10>=x*y*(exp(-h)-p)
        assert log(a*b)+1e-10>=log(4)+psi(x)+psi(y)-psi(z)-2*log1p(1/M)-2*a*b*exp(-h)
        loss+=a*b*exp(-h)
        st.append(z)
    assert m*r(1)-r(st[0])+1e-9>=loss-16*m*M*M*p
rng=Random(108)
for m in [2,4,32,128]:
    for mode in ['comb','balanced','random','tips','starts']:
        heights=[]
        for k in range(m,1,-1):
            h={'tips':0.,'starts':25.}.get(mode,10+14*(m-k)/m)
            i,j={'comb':(-1,0),'balanced':(0,0)}.get(mode,(rng.randrange(k),rng.randrange(k-1)))
            heights.append((h,i,j))
        for M in (2,10,32):
            audit(25,heights,M)
print('local checks passed')
for q,s in [(4,12),(8,20),(16,40),(48,40),(100,30),(1000,60)]:
    T=q+s
    J=floor(s/(2*log(4)))
    charge(20*J)
    k=2**J
    v=q-2*s/k
    cost=s/k
    z=1.
    loss=0
    for i in range(1,J+1):
        h=v+(i-2)*log(4)
        assert 0<h<T
        cost+=(h-q)*2**-i
        loss+=z*z*exp(q-h)*2**-i
        z=2*z-z*z*exp(-h)
    assert k*k<=exp(min(T,700))
    assert cost+s/k<=1e-10
    assert z*exp(-min(T,700))<.5
    print('high',q,s,J,round(loss,9),'error <=',(2*k+2)*exp(-s)+loss/k)
print('charged',used)
