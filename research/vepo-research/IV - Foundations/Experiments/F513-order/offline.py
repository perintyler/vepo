from fractions import Fraction as Q
from math import prod,comb
import itertools
units=0
def charge(c):
    global units
    assert units+c<=600000
    units+=c
def rule(r):
    for k in range(1,40):
        charge((r+1)**3)
        x=[Q(i,2**k) for i in range(r)]+[Q(1)]
        if x[-2]>=1:
            continue
        w=[1/prod(a-b for b in x if a!=b) for a in x]
        if sum(abs(u)*a**r for u,a in zip(w,x))<=Q(5,4):
            assert all(sum(u*a**j for u,a in zip(w,x))==int(j==r) for j in range(r+1))
            return k,w,x
for r in range(2,11):
    k,w,x=rule(r)
    h=2*r
    while sum(abs(u) for u in w)*3>8*h**(r-1):
        charge(1)
        h*=2
    print(r,k,h)
    if r>4:
        continue
    for t in [2*r-1,2*r,2*r+4]:
        charge((t+1)**3)
        d=[sum(u*a**j for u,a in zip(w,x)) for j in range(t//2+1)]
        best=0
        for cut in (1,2,4,t+1):
            v=c=0
            layers={0:Q(1)}
            for i in range(1,t+1):
                nxt={}
                for s,p in layers.items():
                    for z in (s+1,s-1):
                        charge(i*i)
                        if abs(z)<cut and i<t:
                            nxt[z]=nxt.get(z,0)+p/2
                            continue
                        a=(i+z)//2
                        y=sum(d[j]*Q(t)**(r-j)*sum((-1)**b*comb(i-a,b)*comb(a,2*j-b) for b in range(2*j+1)) for j in range(i//2+1))
                        v+=p*y*y/2
                        c+=p*i/2
                layers=nxt
            assert (v==0)==(t<2*r or cut==1)
            best=max(best,v/(c*t**(2*r-1)))
        print(t,round(float(best),10))
print('units',units)
