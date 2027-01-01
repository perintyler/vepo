from fractions import Fraction as Q
k=64
p=Q(1,4*k)
q=p/2
base=(1-p*p)**k*(1-(1-q)**k)
skip=1-(1-p*p)**k*(1-p*q)*(1-q)**(k-1)
for mass in (Q(31,32),Q(65535,65536)):
    print(mass,float(base*mass),float(skip))
assert base*Q(31,32)<skip<base*Q(65535,65536)
