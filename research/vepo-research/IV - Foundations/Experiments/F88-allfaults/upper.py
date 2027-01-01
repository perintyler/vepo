from math import comb
from functools import cache
charged=0
def charge():
    global charged
    assert charged<85000
    charged+=1
@cache
def best(n,r,b):
    charge()
    if r==0:return n,[]
    if b==1 or n<=r:return 0,[]
    win=0
    sizes=[]
    for t in range(1,n):
        count=0
        for j in range(max(0,t+r+1-n),min(r,t)+1):
            charge()
            count+=comb(t,j)*best(n-t,r-j,b-1)[0]
        if count==win:sizes.append(t)
        if count>win:win=count;sizes=[t]
    return win,sizes
@cache
def tail(n,r,b,k,index):
    charge()
    if r==0:return comb(n,k)
    if b==1 or n<=r:return 0
    t=best(n,r,b)[1][index]
    ans=0
    for j in range(max(0,t+k-n),min(r,t)+1):
        charge()
        ans+=comb(t,j)*tail(n-t,r-j,b-1,k-j,index)
    return ans

from fractions import Fraction as Q
def G(n,j,b):
    if j<1 or j>n:return 0
    return best(n,j-1,b)[0]
def f(n,j,b):
    return Q(G(n,j,b),comb(n,j)) if 1<=j<=n else Q(0)
cases=tests=0
for n in range(2,19):
    for b in range(2,7):
        for k in range(2,n+1):
            charge()
            value,sizes=best(n,k-1,b)
            t=max(sizes)
            s=n-t
            diff=gain=0
            for j in range(1,min(s,k)+1):
                charge()
                d=G(s-1,j-1,b-1)+G(s-1,j,b-1)-G(s,j,b-1)
                assert d==-1 if j==1 else d>=0
                gap=f(s,j-1,b-1)-f(s,j,b-1)
                assert d>=comb(s-1,j-1)*gap
                if k-j<=t:
                    diff+=comb(t,k-j)*d
                    gain+=comb(t,k-j)*comb(s,j)*j*max(0,gap)
            assert diff<=0
            cases+=1
            if value==comb(n,k):continue
            assert t>=k and gain<=comb(t,k-1)*s
            previous=Q(value,comb(n,k))
            for a in range(k,n+1):
                upper=0
                for j in range(1,min(s-a+k,k)+1):
                    charge()
                    upper+=comb(t,k-j)*comb(s,j+a-k)*f(s,j,b-1)
                upper/=Q(comb(n,a))
                assert upper<=previous and (a!=k or upper==previous)
                actual=Q(tail(n,k-1,b,a,-1),comb(n,a))
                assert actual<=upper
                previous=upper
                tests+=1
print(cases,tests,charged)

