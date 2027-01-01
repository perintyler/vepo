from math import log1p,log,ceil
upper=0.
lower=0.
for j in range(2,51):
    gain=2/(j*(j+1))
    upper+=gain*2**(2-j)
    lower+=gain*(1 if j==2 else -log1p(-2**(-j))/log(2)/(j-1))
    if j in (2,3,4,8,16,50):print('partial',j,lower,upper)
for r in (10,20,40,80,160,320,640):
    f=1<<r
    excess=f
    stages=0
    while excess>=f//(r*r):
        # dyadic proof for order of crossing cost
        stages+=1
        excess//=2
    print('dyadic',r,stages,'log2(f) squared',r*r)
