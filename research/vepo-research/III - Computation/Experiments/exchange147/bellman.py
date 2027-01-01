from functools import cache
from math import log2,ceil
@cache
def prices(p,s,B):
    c=[s/log2(p/s)]
    for j in range(B):
        x=c[-1]
        a=min(-2,x-2)
        b=min(x,log2(max(1,x)))
        for _ in range(42):
            m=(a+b)/2
            if m+2**m>x:b=m
            else:a=m
        c.append(b)
    return c

import sys
print(sys.version)
calls=0
gap=0
def potential(u,c):
    if not u:return 0
    return u*(log2(u)+c)*0.5
for p in (256,4096,65536,1048576):
    s=int(p**.75)
    v=prices(p,s,1024)
    for j in [1,2,3,4,5,6,8,12,16,32,64,128,256,512,1024]:
        a,b=v[j],v[j-1]
        assert abs(a+2**a-b)<1e-7
        for u in (1,2,4,8,16,32,64,p//2,p):
            w=min(u,max(1,ceil(log2(u)+a)))
            if u<64:qrange=[w]
            else:qrange=range(min(u,60)+1)
            for q in qrange:
                assert calls+q+1<2700000
                calls+=q+1
                for sign in (0,7):
                    if not sign and q!=w:continue
                    if sign and u<64:continue
                    def f(n,x):
                        val=potential(n,x-sign)
                        return val if sign else max(0,val)
                    delta=q+sum(f(u-i,a)*2**(-i) for i in range(1,q+1))+f(u-q,b)*2**(-q)-f(u,a)
                    if sign:assert delta>=-1e-5,(p,u,j,q,delta)
                    else:
                        gap=max(gap,delta)
                        assert delta<=5,(p,u,j,q,delta)
    print('p prices',p,[round(v[t],4) for t in (1,2,3,4,5,10,20,100,1000)],'max ordinary allowance',gap)
print('transitions',calls)
