from fractions import Fraction as F
from math import comb as C
def hyp(n,m,t,h):
    if h<0 or h>t or m<h or n-m<t-h:return F(0)
    return F(C(m,h)*C(n-m,t-h),C(n,t))
def one(n,j,a,b):
    return sum(hyp(n,j,a,h)*hyp(n,n-j,b,1-h) for h in [0,1])
used=0
for m in range(2,129):
    p=F(m,2*m-1)
    assert used+4*(m+1)+8<=60000
    used+=4*(m+1)+8
    for a in range(4):
        b=3-a
        if max(a,b)>m: continue
        base=sum((2 if j*2>m else 1)*hyp(2*m,m,m,j)*one(m,j,a,b)
                 for j in range((m+1)//2,m+1))
        if base>p:print('fair',2*m,a,base,p)
        if m%2==0:
            for seen in (0,1):
                if a-seen<0 or a-seen>m-1:continue
                v=hyp(m-1,m//2-1,a-seen,0)*hyp(m,m//2,b,1-seen)
                if not seen:v+=hyp(m-1,m//2-1,a,1)*hyp(m,m//2,b,0)
                adj=base+hyp(2*m,m,m,m//2)*(v-one(m,m//2,a,b))
                if adj>p:print('distinguished',2*m,a,seen,adj,p)
print('charged',used)
