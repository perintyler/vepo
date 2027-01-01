from math import comb
from fractions import Fraction as F
ops=0
def step():
    global ops
    assert ops<300000
    ops+=1
def U(n,t):return comb(n,2)-comb(n-t,2)
for r in (2,3,4):
    p=F(1,2)
    for h in (16,64,256,1024):
        step()
        k=h*h
        n=k*h
        leaves=k-(r-1)*h
        ratio=(1-(1-p**(r-1))**h)*leaves*p*(n-k)/(p**r*k*(n-1))
        assert ratio<p**(1-r)
        print('independent',r,h,float(ratio))
for h in (3,4,5,6):
    N=(1<<h)-1
    for u in range(1,N+1):
        for v in range(1,u):
            step()
            assert sum(1 for z in range(N+1) if (z&u).bit_count()%2 and (z&v).bit_count()%2)==(N+1)//4
for h in (8,12,16,20,24,28):
    step()
    N=(1<<h)-1
    k=1<<(h//2)
    assert k<=N//2 and h<k-1
    n=comb(N,2)
    ratio=F(N,N+1)*U(n,comb(k-h,2))*4/(comb(k,2)*(n-1))
    assert ratio<4
    print('pairwise',h,float(ratio))
for h in (2,4,6,8,10):
    m=1<<h
    counts=[0]*(2*m+h)
    for s in range(m):
        step()
        hits=0
        for j in range(m):
            d=(j-s)%m
            a=d%2==0
            b=d==0 or (d>1 and d%2==1)
            counts[2*j]+=a;counts[2*j+1]+=b
            hits+=a*b
        assert hits==1
        for i in range(h):counts[2*m+i]+=s>>i&1
    assert set(counts)=={m//2}
    print('correlated',m,m/((h+2)//2))
print('cases',ops)
