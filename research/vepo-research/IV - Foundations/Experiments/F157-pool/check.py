from itertools import product
from fractions import Fraction as F
from math import log2,ceil
from collections import Counter
units=0
def tick(t):
    global units
    units+=t
    assert units<=400000
def fail(pool,t):
    n=len(pool)+1
    tick(n*t*2)
    a=[1]+[0]*(t-1)
    for i in pool:
        a=([sum(a)]+a[:-1]) if i else ([0]+[2*x for x in a[:-1]])
    p=1-F(sum(a),2**len(pool))
    mu=sum(F(1,2**(sum(pool[i:i+t])+int(i>0))) for i in range(n-t)
           if not i or pool[i-1])
    assert mu/(1+mu)<=p<=mu
    return p
for n in range(3,11):
    t=max(2,n//2)
    for mask in product([0,1],repeat=n-1):fail(mask,t)
for n in [128,512,2048]:
    t=ceil(log2(n)+log2(log2(n)))
    for r in [0,int(n/t*(t-log2(n)))]:
        mask=[1-((i+1)*r//(n-1)-i*r//(n-1)) for i in range(n-1)]
        print(n,t,r,float(fail(mask,t)))
for t in [2,3,4]:
    words=Counter()
    errors=0
    for bits in product([0,1],repeat=3*t):
        pos=[]
        ans=[]
        for i in range(3):
            for j in range(i*t,(i+1)*t):
                tick(1)
                pos.append(j)
                ans.append(bits[j])
                if not bits[j]:break
            errors+=int(ans[-1]==1)
        words[tuple(pos),tuple(ans)]+=1
    positions=Counter()
    for (p,a),c in words.items():positions[p]+=c
    print('t',t,'conditional entropy',sum(v*log2(positions[p]/v) for (p,a),v in words.items())/2**(3*t),
          'prediction errors',F(errors,2**(3*t)))
    assert errors==3*2**(2*t)
print('units',units)
