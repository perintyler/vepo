from itertools import product
from collections import Counter
from random import Random
import hashlib
def periods(x):
    z=[0]*len(x)
    for i in range(1,len(x)):
        j=z[i-1]
        while j and x[j]!=x[i]:j=z[j-1]
        z[i]=j+int(x[j]==x[i])
    return len(x)-z[-1]
def ok(s,p):
    return s[:-p]==s[p:]
def build(s,b,m):
    index={}
    w=b
    while 3*w<=len(s):
        bits=[]
        for i in range(0,len(s)-3*w+1,w):
            x=s[i:i+3*w]
            bits.append(periods(x)<=w)
            m.update(setup=3*w,bits=1,peroffset=w)
        index[w]=bits
        w*=2
    return index
def test(n,read,index,b,i,j,p,m):
    w=b
    while w<p:w*=2
    l=(i+w-1)//w
    r=j//w
    if r-l<3:return ok(read(i,j),p)
    for h in range(l,r-2):
        m['flags']+=1
        if not index[w][h]:return False
    if not ok(read(i,(l+2)*w),p):return False
    return ok(read(r*w-p,j),p)
totals=Counter()
sig=hashlib.sha256()
def check(s,b,Q,m):
    index=build(s,b,m)
    for i,j,p in Q:
        assert 0<=i<j<=len(s) and 1<=p<=j-i
        reads=0
        def read(a,z):
            nonlocal reads
            assert i<=a<=z<=j
            reads+=z-a
            return s[a:z]
        predicted=test(len(s),read,index,b,i,j,p,m)
        real=ok(s[i:j],p)
        assert predicted==real,(s,b,i,j,p,predicted,real)
        assert reads<=min(j-i,10*max(b,p))
        cost=0
        for k in range(i,j-p):
            cost+=2
            if s[k]!=s[k+p]:break
        m.update(calls=1,raw=reads,whole=j-i,direct=cost,yes=int(real))
        sig.update(repr((b,i,j,p,reads,real)).encode())
def emit(name,m):
    print(name,dict(m))
    totals.update(m)
m=Counter()
for n in range(1,9):
    Q=[(i,j,p) for i in range(n) for j in range(i+1,n+1) for p in range(1,j-i+1)]
    for x in product(b'ab',repeat=n):
        for b in (1,2,3):
            check(bytes(x),b,Q,m)
emit('exhaust',m)
rng=Random(902)
n=2048
Q=[(rng.randrange(20),n-rng.randrange(20),rng.choice([1,2,3,4,5,7,8,15,16,17,32,64,125,257,500])) for _ in range(500)]
for label,x in [('constant',b'a'*n),('three',(b'abc'*n)[:n]),('mixed',rng.randbytes(n)),('defect',b'a'*963+b'b'+b'a'*(n-964))]:
    for b in (4,16,64):
        m=Counter()
        check(x,b,Q,m)
        assert m['bits']<2*n/b
        emit(label+str(b),m)
m=Counter()
for i in range(16):
    s=rng.randbytes(2048)
    check(s,8,[(j,j+11,3) for j in range(0,2000,4)],m)
emit('short',m)
print('total',totals['calls'],sig.hexdigest())
assert totals['calls']<=300000
def weak(x):
    return [periods(x[i:i+6])<=3 for i in range(0,len(x)-5,3)]
x=b'bababa'*50+b'bab'
assert ok(x,2)
for i in range(3,len(x)-3,6):
    y=x[:i]+b'bab'+x[i+3:]
    assert not ok(y,2) and weak(x)==weak(y)
print('weak indistinguishable variants',50)
