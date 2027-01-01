from fractions import Fraction as F
from math import log,log1p,exp
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
for l in [1,1.25,2,4,5,9,16,60,64,200,1024,4096]:
    def reward(c):
        return 0 if c>=l else l*log(l/c)-l+c
    best=[0.,0.]
    for n in range(2,129):
        charge(n//2)
        best.append(max(best[x]+best[n-x]+reward(x*(n-x)) for x in range(1,n//2+1)))
    s=B=G=0.
    k=1
    while k*k<l:
        charge(4)
        s+=log(l/k**2)/(2*k)
        B+=(l-k*k)/(2*k)
        G+=reward(k*k)/(2*k)
        k*=2
    assert abs(B-(l*s-G))<1e-9
    assert abs(best[128]/128-G)<1e-9
    assert all(best[i]<=G*i+1e-8 for i in range(129))
    print('dual',l,k,round(s,6),round(B,6))
    # exact survival on an equal binary construction at p=2^-t
    for t in [16,24,40]:
        p=F(1,2**t)
        z=F(1)
        x=1
        while x<k:
            charge(20)
            z=2*z-p*F(l)*z*z/x**2
            x*=2
        # -log((1-p)^k/(1-pz)) / (k p²)
        d=-log1p(float((1-p)**k/(1-p*z)-1))/(k*float(p)**2)
        if l in (2,5,64,4096):print(t,round(d,8))
        if t==40:assert abs(B-d)<1e-3
print('charged',used)
