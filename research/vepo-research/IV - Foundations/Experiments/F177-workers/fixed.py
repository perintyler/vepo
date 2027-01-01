from fractions import Fraction as F
from itertools import product
from math import log2,comb
units=0
def tick(n=1):
    global units
    units+=n
    assert units<120000
# Every three-stage table is a five-bit instance.
answers=list(product((0,1),repeat=5))
needed=[]
for v in answers:
    mid=1+v[0]
    needed.append(1+(1<<mid)+(1<<(3+v[mid])))
# For each initial batch and transcript, optimize terminal coverage by size.
parts=[]
for first in range(32):
    classes={}
    for i,v in enumerate(answers):
        key=tuple(x for j,x in enumerate(v) if first>>j&1)
        classes.setdefault(key,[]).append(i)
    choices=[]
    for subset in classes.values():
        opt={}
        for last in range(32):
            if last&first:continue
            tick(len(subset))
            covered=sum((needed[i] & (first|last))==needed[i] for i in subset)
            opt[last.bit_count()]=max(covered,opt.get(last.bit_count(),0))
        choices.append(opt)
    parts.append((first.bit_count(),choices))
for i in range(1,21):
    w=F(i,20)
    h=max(F(1,2),w)
    z=2*w*h/(1+w*h)
    tick(sum(sum(map(len,choices)) for k,choices in parts))
    value=max(z**k*sum(max(w**a*b for a,b in row.items()) for row in choices)/32 for k,choices in parts)
    assert value==z*w*w*h
def H(x):
    return 0 if x==0 or x==1 else -x*log2(x)-(1-x)*log2(1-x)
for t in (52,468,1872):
    for cap in sorted({(3*t+1)//2,(14*t)//9,(5*t)//3,(23*t)//13,19*t//10,2*t}):
        a=cap/t
        l=cap-t
        u=t-l
        b=2*cap-3*t
        x=min(b,max(l/5,(b-u)/2))
        rate=1-l/t*H(x/l)-min(u,b-2*x)/t
        tick(b+1)
        gain=sum(comb(l,j)*F(2)**min(u,b-2*j) for j in range(b+1))
        achieved=1-(log2(gain.numerator)-log2(gain.denominator))/t
        assert rate-1e-9<=achieved<=rate+2*log2(t+1)/t
        print(t,round(a,6),round(rate,6),round(achieved,6))
print('units',units)
