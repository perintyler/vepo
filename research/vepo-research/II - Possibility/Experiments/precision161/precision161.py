from math import gcd
from random import Random
from itertools import product
from order_blocks import Work
def floors(n,m,a,b,w):
    result=0
    while True:
        w.charge('euclid',1,2000000)
        q,a=divmod(a,m)
        h,b=divmod(b,m)
        result+=q*(n*(n-1)//2)+h*n
        if a==0:return result
        n,b=divmod(a*n+b,m)
        if not n:return result
        m,a=a,m
def query(k,A,B,w):
    assert k>0 and min(A,B)>=0 and A+B>0
    if A>B:
        y,x,t=query(k,B,A,w)
        return x,y,t
    if A==0:return 1,1,B
    def count(n,t):
        w.charge('count',1)
        return (floors(n,2*B,2*A,A+B+t,w)
               -floors(n,2*B,2*A,A+B-t-1,w))
    def first(hi,test):
        lo=-1
        while lo+1<hi:
            mid=(lo+hi)//2
            if test(mid):hi=mid
            else:lo=mid
        return hi
    N=1<<(k-1)
    t=first(B-A,lambda t:count(N,t)>0)
    x=2*first(N-1,lambda i:count(i+1,t)>0)+1
    y=2*((A*x+B+t)//(2*B))-1
    assert 1<=y<2*N and abs(A*x-B*y)==t and gcd(x,y)==1
    return x,y,t
def witness(k,A,B,w):
    x,y,t=query(k,A,B,w)
    M=(1<<k)-1
    mask=((M+x)//2)|(((M-y)//2)<<k)
    order=[i for i in range(2*k) if mask>>i&1]+[2*k]+[i for i in range(2*k) if not (mask>>i&1)]
    assert sorted(order)==list(range(2*k+1))
    cut=peak=0
    for i in order:
        if i==2*k:cut=(A+B)*M-cut
        else:cut+=(1 if mask>>i&1 else -1)*((A if i<k else B)<<(i%k))
        peak=max(peak,cut)
    assert cut==0 and peak*2==(A+B)*M+t
    return peak
def run():
    rng=Random(16101)
    for k in range(1,9):
        w=Work()
        M=(1<<k)-1
        values=range(1,M+1,2)
        primitive=[(x,y) for x in values for y in values if gcd(x,y)==1]
        assert len(primitive)>=(M+1)**2//8
        if k<=5:
            for x,y in primitive:
                assert query(k,y,x,w)==(x,y,0)
                balanced=[]
                for left,right in product(range(M+1),repeat=2):
                    w.charge('all',1)
                    if y*(2*left-M)+x*(2*right-M)==0:balanced.append((left,right))
                assert balanced
        for A,B in [(0,5),(3,0),(9,9)]+[(rng.randrange(1,1000),rng.randrange(1,1000)) for _ in range(120)]:
            peak=witness(k,A,B,w)
            w.charge('oracle',len(values)**2)
            # Simultaneous sign reversal leaves the same cost.
            best=min(abs(A*x-B*y) for x in values for y in values)
            assert 2*peak==(A+B)*M+best
        print(k,len(primitive),dict(w))
    a,b=1,1
    for _ in range(300):a,b=b,a+b
    for k,A,B in [(32,54321,12346),(128,1153,2045),(300,a,b),(1024,10**55+3,10**56+8)]:
        w=Work()
        peak=witness(k,A,B,w)
        print('large',k,A,B,2*peak-((1<<k)-1)*(A+B),dict(w))
if __name__=='__main__':run()
