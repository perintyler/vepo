from fractions import Fraction
from math import comb
cost=0
def tick(n):
    global cost
    assert cost+n<=940000
    cost+=n
n=4
for k in (1,2,3):
    m=n+2
    N=1<<m
    size=2*m+2
    tick((size+1)*(1<<size))
    f=[int((x&15).bit_count()>=k or x&48==48) for x in range(N)]
    g=[1-f[N-1-x] for x in range(N)]
    def combine(x):
        return int(bool((x&1 and f[x>>2&(N-1)]) or (x&2 and g[x>>(2+m)]) or x&3==3))
    a=[combine(x) for x in range(1<<size)]
    assert sum(a)*2==len(a)
    def terms(a):
        b=a.copy()
        for i in range(len(a).bit_length()-1):
            for x in range(len(a)):
                if x>>i&1:b[x]-=b[x^1<<i]
        return {x for x,v in enumerate(b) if v}
    H=terms(a)
    F,G=terms(f),terms(g)
    assert len(H)==2*len(F)+2*len(G)+1
    for i in range(size):
        cnt=sum(x>>i&1 for x in H)
        if i==0:expect=2*len(F)+len(G)+1
        elif i==1:expect=2*len(G)+len(F)+1
        else:expect=2*sum(x>>((i-2)%m)&1 for x in (F if i<2+m else G))
        assert expect==cnt
        influence=Fraction(sum(a[x]!=a[x|1<<i] for x in range(len(a)) if not x>>i&1),len(a)//2)
        if i<2:
            assert influence==Fraction(sum(f if i==0 else g),N)
        else:
            t=1<<((i-2)%m)
            assert influence==Fraction(sum(f[x]!=f[x|t] for x in range(N) if not x&t),2*N)
    print('truth',n,k,sum(a),len(F),len(G),len(H),cost)
for n in (16,32,64,128,256,512,1024,2048):
    k=n//4;b=0
    while n*n*3**b>4**b:b+=1
    tick(n+1)
    B=sum(comb(n,j) for j in range(k))
    R=(2**n-B+1)*2**b-1
    S=B*3**b
    v=(2**n-B+comb(n-1,k-1))*2**b
    assert R+2*S+1>v and 2*R+S+1>v
    assert v>R+1
    for j in range(n//8):
        tick(j+1)
        m=n-j
        low=0
        for l in range(1,k+1):
            low+=comb(m,l-1)
            if l<k-j:continue
            assert 3*comb(m-1,l-1)>low
            assert comb(m-1,l-1)>1
    h=2+4*b
    print('scale',n,b,h,h-2<k,R>S,n//32,float(1-Fraction(3,4)**b/2),cost)
