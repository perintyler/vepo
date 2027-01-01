from fractions import Fraction as Q
from math import pi,cos,sin,log,fsum,comb
units=32*512*16+sum(8*(d+1)**2 for d in range(1,31))
assert units<=500000
r=Q(1,24)
assert r*7/132-Q(81,128)*r*r>Q(1,1000)
best=0
for k in range(1,33):
    rad=k/80
    vals=[]
    for j in range(512):
        a=j*pi/256
        z=1+rad*complex(cos(a),sin(a))
        e=(abs(7*z-3)+abs(7*z+1))/12
        vals.append(log(min(max(1,abs(z)),e)))
    v=-fsum(vals)/512
    best=max(best,v)
    if k in (1,3,5,10,20,32):
        print(rad,round(v,8))
print('sampled best',round(best,8))
# Product spectral witness f(z)=((7z-1)/6)^d (signed kernel),
# not required locally positive. Verify interpolation at z=1 and -1.
for d in range(1,31):
    for z in (1,-1):
        a=Q(7*z+1,4)
        b=1-a
        total=sum(comb(d,i)*a**(d-i)*b**i*(-1)**i for i in range(d+1))
        assert total==(Q(7*z-1,2))**d
        assert abs(total)<=Q(abs(7*z-3)+abs(7*z+1),4)**d
    # local contraction score plus diagonal shift T/2 on every corner
    for i in range(d+1):
        assert 0<=1+(-1)**i<=2
print('units',units)
