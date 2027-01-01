from fractions import Fraction as F
from math import comb as C
def hyp(n,m,t,h):
    if h<0 or h>t or m<h or n-m<t-h:return F(0)
    return F(C(m,h)*C(n-m,t-h),C(n,t))
def one(n,j,a,b):
    return sum(hyp(n,j,a,h)*hyp(n,n-j,b,1-h) for h in [0,1])
used=0
for m in range(2,257):
    if m%2 and m>5: continue
    assert used+4*((m+1)//2+1)+24<=105000
    used+=4*((m+1)//2+1)+24
    p=F(m,2*m-1)
    weights={j:(2 if j*2>m else 1)*hyp(2*m,m,m,j) for j in range((m+1)//2,m+1)}
    if m in (3,4,5):
        j=m//2+1
        shift=(sum(w*one(m,i,0,3) for i,w in weights.items())-p)/(one(m,j,0,3)-one(m,m-j,0,3))
        weights[j]-=shift
        weights[m-j]=shift
        assert min(weights.values())>=0
        print(m,shift,sum(i*w for i,w in weights.items()))
    for a in range(4):
        b=3-a
        if max(a,b)>m: continue
        base=sum(w*one(m,j,a,b) for j,w in weights.items())
        assert base<=p,(m,a,base,p)
        if m%2 or m==4: continue
        for x,y in ((a,b),(b,a)):
            for seen in (0,1):
                if x-seen<0 or x-seen>m-1:continue
                for hit in (0,1):
                    v=sum(hyp(m-1,m//2-hit,x-seen,h)*hyp(m,m//2,y,1-h-seen*hit)
                          for h in (0,1))
                    adj=base+hyp(2*m,m,m,m//2)*(v-one(m,m//2,a,b))
                    if adj>p:print('distinguished',2*m,a,x,seen,hit,adj,p)
print('charged',used)
