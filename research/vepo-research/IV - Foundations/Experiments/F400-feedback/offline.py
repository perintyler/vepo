from fractions import Fraction as F
from itertools import product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def verify(N,q):
    delta=F(1,1024*N*N)
    h=F(1,8*N)
    t=[F(1,4)+F(2*i+1,4*N) for i in range(N)]
    B=4
    for l in range(q):
        charge(6*N*N)
        w=[12*delta/h*((i//(B**l))%B) for i in range(N)]
        assert sum(w)<=1
        def f(x):
            return sum(a*max(b,x) for a,b in zip(w,t))
        for i,x in enumerate(t):
            gap=(f(x+h)+f(x-h)-2*f(x))/4
            assert gap==h*w[i]/4
            for e in (-delta,0,delta):
                assert round((gap+e)/(3*delta))==(i//(B**l))%B
for n in (5,13,27):verify(n,4)
def run(N,qs):
    m=N
    sizes=[m]
    for q in qs:
        if m==1:break
        B=4*N//m
        assert m*(B-1)<=4*N
        m=(m+B**q-1)//B**q
        sizes.append(m)
    return sizes
for N in range(2,513):
    for qs in product(range(1,4),repeat=4):
        charge(8)
        m=N
        coeff=1
        for q,k in zip(qs,run(N,qs)[1:]):
            coeff*=1+q
            assert k==1 or 3**(coeff-1)*k<=2**(coeff-1)*N
for N in (2**12,2**32,2**128):
    for q in (1,2,4,8):
        charge(20)
        print(N.bit_length()-1,q,[(x-1).bit_length() for x in run(N,[q]*10)])
    for r in (1,2,3):
        q=1
        while run(N,[q]*r)[-1]>1:
            charge(4)
            q+=1
        print('rounds',r,'workers',q)
print('with replay',2*units)
