from fractions import Fraction as Q
from math import comb,sqrt,ceil,isqrt
D=[1,2,3,6,8,12,16,24,32,48,64]
units=sum((d+1)**3+12*(d+1)**2 for d in D)
assert units<=600000
z=(1+sqrt(65))/4
print("limit",round(sqrt((4*z*z+4*z+8)/z**(4/3))/3,9))
def upper(q):
    m=isqrt(q.numerator//q.denominator)
    return m+(m*m<q)
for d in D:
    k=d
    t=2**d
    while 2*t<3**d:
        k-=1
        t+=comb(d,k)*2**k
    assert 2*t>=3**d
    a=[sum(comb(d,i)*sum(comb(i,j)*comb(d-i,h-j)*(-3)**(d-i-h+j)
                         for j in range(max(0,h-d+i),min(i,h)+1))
           for i in range(k,d+1))*7**h for h in range(d+1)]
    assert sum(a)==4**d*t
    energy=sum(Q(8**d*x*x,comb(d,h)*7**h*16**d) for h,x in enumerate(a))
    # independent tilted count via coefficient rows (4s+2)^i(2s+8)^(d-i)
    # compare by summing over first string and all second strings
    direct=sum(comb(d,i)*sum(comb(i,j)*comb(d-i,l)*4**j*2**(i-j+l)*8**(d-i-l)
              for j in range(i+1) for l in range(max(0,k-j),d-i+1))
              for i in range(k,d+1))
    assert energy==direct
    print(d,k,round(float(t/3**d),5),upper(energy/(t*t)),ceil(Q(4**d,3**d)),round(float(energy/(t*t))**(.5/d),7))
print("units",units)
