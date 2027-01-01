from math import isqrt,prod
from functools import cache
N=8192
units=N*40
S=10**20
a=[1000,-974,-51,-53,-273,-2,148]
b=[1000,-261,25,-73,-207,0,117]
@cache
def cosine(i):
    # interval for S cos(i pi/(2N))
    i=i%(4*N)
    if i>2*N:
        return cosine(4*N-i)
    if i>N:
        l,h=cosine(2*N-i)
        return -h,-l
    if i==N:
        return 0,0
    if i==0:
        return S,S
    l,h=cosine(2*i)
    return isqrt((S+l)*S//2),isqrt((S+h)*S//2)+1
def build(v):
    base=sum(x*x for x in v)*S
    coeff=[2*sum(x*y for x,y in zip(v,v[j:])) for j in range(1,len(v))]
    # derivative bound on complex polynomial in angle, arc half length pi/(2N)
    extra=(sum(j*abs(x) for j,x in enumerate(v))*11*S+7*N-1)//(7*N)
    def upper(k):
        sq=base+sum(c*cosine(j*k)[int(c>0)] for j,c in enumerate(coeff,1))
        return isqrt(sq*S)+1+extra
    return upper
A,B,C,D=map(build,(a,b,[7*y-3*x for x,y in zip(a,b)],[7*y+x for x,y in zip(a,b)]))
def upper(i):
    return min(12*max(A(i),B(i)),C(i)+D(i))
num=prod(upper(2*j+1) for j in range(N))
den=(12000*S)**N
assert num*1000**N<den*978**N
print("geometric envelope < 978/1000")
print("units",units)
