from fractions import Fraction as F
from math import comb
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def two_stage(h,t):
    # Integrate exactly over absolute pilot scores below successive cutoffs.
    m=h-t
    B=comb(h,2)
    charge((t//2+1)*10)
    prob=residual=F(0)
    best=(F(1),0,0)
    for s in range(t%2,t+1,2):
        mass=F((2 if s else 1)*comb(t,(t+s)//2),2**t)
        prob+=mass
        residual+=mass*F(m*s*s+comb(m,2),B)
        for i in range(1,10):
            p=F(i,10)
            cost=1-p*F(m,h)*prob
            variance=1+p*residual/(1-p)
            best=min(best,(cost*variance,i,s))
        if s*s<=t//4:
            assert 1+residual/9<=1+prob*F(m*t//4+comb(m,2),9*B)
    assert prob==1 and residual==1-F(comb(t,2),B)
    return best

for h in (3,4,5,8,16,32,64,128,256):
    value,t=min((two_stage(h,t),t) for t in range(1,h))
    print(h,t,value[1],value[2],round(float(value[0]),8))
    if h>3:assert value[0]<1
print('charged incl replay',used*2)
