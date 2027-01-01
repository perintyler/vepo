from math import comb
from fractions import Fraction as F
from functools import cache
from itertools import product
cells=strings=0
@cache
def seen(h,n):
    global cells
    a=[1]+[0]*h
    for _ in range(n):
        cells+=h+1
        a=[0]+[j*a[j]+(h-j+1)*a[j-1] for j in range(1,h+1)]
    assert sum(a)==h**n
    return a
@cache
def cover(h,k,n):
    if not k: return F(1)
    return sum(F(a*comb(j,k),comb(h,k)*h**n) for j,a in enumerate(seen(h,n)) if j>=k)
def update(h,a,b,cap):
    return sum(F(count,h**a)*cover(h-j if h-j<=cap else h,h-j,b)
               for j,count in enumerate(seen(h,a)))
def exhaustive(h,m):
    global strings
    for a in range(m+1):
        answer=F()
        for xs in product(range(h),repeat=a):
            u=h-len(set(xs))
            n=max(1,u)
            k=0
            for ys in product(range(n),repeat=m-a):
                strings+=1
                if strings>2000000: raise OverflowError
                k+=len(set(ys))>=u
            answer+=F(k,h**a*n**(m-a))
        assert answer==update(h,a,m-a,h)
if __name__=='__main__':
    for h in (3,4): exhaustive(h,h*2)
    print('strings',strings)
    for h in [4,8,12]:
        for k in [0,1,2,h//2,h]:
            m=h*2
            p,a=max((update(h,a,m-a,k),a) for a in range(m+1))
            code=sum(comb(h,i) for i in range(k+1))+int(k<h)
            print(h,k,0 if k==0 else (code-1).bit_length(),a,p,round(float(p),6))
            if k==0: assert p==cover(h,h,m)
    print('cells',cells)
