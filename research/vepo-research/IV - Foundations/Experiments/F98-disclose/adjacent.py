from math import comb as C,isqrt
from fractions import Fraction as F
def hyp(m,j,a,h):
    return F(C(j,h)*C(m-j,a-h),C(m,a)) if h<=a else 0
def value(m,j,a,b):
    return sum(hyp(m,j,a,h)*hyp(m,m-j,b,1-h) for h in (0,1))
def cells(m):
    for k in (2,3,4):
        for a in range(max(0,k-m),min(k,m)+1): yield a,k-a
def adj(m):
    n=2*m
    v=F(n*n,n-1)
    j=(n+isqrt(int(v)))//4
    a=4*j-n
    w=(v-a*a)/(8*a+16)
    return {j:1-w,j+1:w}
if __name__=="__main__":
    used=0
    for m in range(2,257):
        assert used+24<=20000
        used+=24
        p=F(m,2*m-1)
        q=adj(m)
        assert all(v>=0 for v in q.values())
        for a,b in cells(m):
            risk=sum(w*value(m,j,a,b) for j,w in q.items())
            if a+b==2: assert risk==p
            if risk>p: print('exception',2*m,(a,b),risk,p)
    print('charged',used)
