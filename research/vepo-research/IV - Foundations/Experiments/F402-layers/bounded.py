from itertools import product
from math import comb
units=0
def charge(k):
    global units
    assert units+k<=400000
    units+=k
def count(q,L,C):
    lo,hi=0,L+1
    while hi-lo>1:
        charge(1)
        t=(hi+lo)//2
        if C*comb(q+t,q+1)<=L:lo=t
        else:hi=t
    return C*comb(q+lo,q)+q*(L-C*comb(q+lo,q+1))//(lo+1)
def oracle(q,L,C):
    zero=(0,)*q
    dp={zero:C}
    for w in product(range(L+1),repeat=q):
        if not any(w):continue
        charge(len(dp)*C)
        for prev,total in list(dp.items()):
            for t in range(1,C+1):
                cur=tuple(a+t*b for a,b in zip(prev,w))
                if max(cur)<=L:dp[cur]=max(dp.get(cur,0),total+t)
    return dp
for q,L in ((1,12),(2,7),(3,4),(4,2),(5,1),(6,1)):
    for C in (1,2,3):
        dp=oracle(q,L,C)
        for b in range(L+1):
            charge(len(dp))
            assert max(v for w,v in dp.items() if max(w)<=b)==count(q,b,C)
        if q==2 and C==1:
            assert max(v for (x,y),v in dp.items() if x==0 and y<=2)==2<count(q,1,C)
        print(q,L,C,count(q,L,C))
for N in (2**12,2**32,2**128):
    for r in (1,2,3):
        L=32*N-1
        for q in range(1,100):
            C=1
            for _ in range(r):C=count(q,L,C)
            if C>=N:break
        assert C>=N
        print(N.bit_length()-1,r,q)
print('with replay',2*units)
