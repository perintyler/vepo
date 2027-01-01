"""Exact interpolation. Check the correction against factorial moments."""
from math import comb, factorial, isqrt, prod
from fractions import Fraction as Q

charge = 0
for n, d, k in [(256,4,2),(1024,4,5),(2048,8,10),(4096,8,15),
                (8192,8,24),(16384,8,35),(256,16,20)]:
    bill = 24*(k+1)**2 + 8*(n//d+k*isqrt(n//(d*k))+1)
    assert charge+bill <= 120000
    charge += bill
    h = isqrt(n//(d*k))
    if not h:
        assert k>n//d
        print(n,d,k,"outside range")
        continue
    x = [n//d + (i-k//2)*h for i in range(k+1)]
    assert 0<=x[0]<x[-1]<n
    L = [Q(prod(n-b for b in x if b!=a),prod(a-b for b in x if b!=a)) for a in x]
    p = [comb(n,a)*(d-1)**(n-a) for a in x]
    w = Q(min(p),2) * Q(h,n)**k * Q(factorial(k),2**k)
    diff = [(a,-w*l) for a,l in zip(x,L)] + [(n,w)]
    assert all(P>=2*w*abs(l) for P,l in zip(p,L))
    for i in range(k+1):
        assert sum(t*comb(a,i) for a,t in diff)==0
    assert sum(t*comb(a,k+1) for a,t in diff)>0
    print(n,d,k,h,x[0],x[-1],"extra mass >= 2^",w.numerator.bit_length()-(w.denominator*d**n).bit_length()-1)
print('charged',charge)
