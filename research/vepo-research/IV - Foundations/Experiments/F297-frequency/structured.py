from itertools import combinations
from math import log2
count=0
def tick(n):
    global count
    assert count+n<=1000000
    count+=n
def terms(v):
    a=v.copy()
    for i in range((len(a)-1).bit_length()):
        for x in range(len(a)):
            if x>>i&1:a[x]-=a[x^1<<i]
    return {x:y for x,y in enumerate(a) if y}
T=[x for x in range(32) if x.bit_count()==3][:5]
T=set(T+[63-x for x in T])
f=[int(x.bit_count()>=3 and x not in T) for x in range(64)]
M=terms(f)
assert 63 not in M and all(63^1<<j in M for j in range(6))
tick(64)
q=1
freq=1
for d in range(1,7):
    tick(len(M)*7)
    total=sum(q**x.bit_count() for x in M)
    popular=max(sum(q**x.bit_count() for x in M if x>>j&1) for j in range(6))
    freq*=popular/total
    q=total
    print('composition',d,log2(q),freq)
for t in (3,4,5,6,7,8,9,10,11,12,20,40,80,160):
    h=1<<(t-1)
    r=2*h-1-t+t*(h-1)
    u=h-1+h-1+h//2
    print('directed',t,log2(r),u/r,u*log2(r)/r)
    if t>12:continue
    out=[0]*t;inc=[0]*t
    n=0
    for i in range(t):
        for j in range(t):
            if i!=j:
                out[i]|=1<<n
                inc[j]|=1<<n
                n+=1
    tick((t+2)*h)
    A={sum(out[i] for i in range(t) if x>>i&1):(-1)**(1+x.bit_count()) for x in range(1,1<<t) if x.bit_count()>1}
    for i in range(t):
        y=inc[i]
        while y:
            assert out[i]|y not in A
            A[out[i]|y]=(-1)**(1+y.bit_count())
            y=(y-1)&inc[i]
    assert len(A)==r
    assert all(sum(bool(x&1<<i) for x in A)==u for i in range(n))
    if t<=4:
        tick((n+1)*(1<<n))
        vals=[int(any((a&x)==a and x&b for a,b in zip(out,inc))) for x in range(1<<n)]
        assert terms(vals)==A
print('units',count)
