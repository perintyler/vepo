"""Reveal latent prefix choices, leave task draws hidden. Upper bound all continuous laws."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import prod
if not __debug__: raise RuntimeError
c=Counter(reserve=4000)
def tick(key):
    if c.total()>=190000: raise RuntimeError("cap")
    c[key]+=1

def seen(a):
    d={15:1}
    for _ in range(a):
        q=Counter()
        for m,v in d.items():
            for i in range(4):
                tick("early")
                q[m&~(1<<i)]+=v
        d=q
    assert sum(d.values())==4**a
    return d

def score(prefix,missing):
    # Conditional coverage for each subset, scaled by 12**b.
    avoid=[]
    for m in range(16):
        tick("term")
        avoid.append(prod(12-(12//k)*(m&((1<<k)-1)).bit_count() for k in prefix))
    values=[]
    for m in sorted(missing):
        tick("mask")
        val=sum((-1)**j.bit_count()*v for j,v in enumerate(avoid) if j&m==j)
        values.append((m.bit_count(),val))
    return tuple(v for k,v in sorted(values))

def bound(a):
    b=8-a
    missing=seen(a)
    weights=[missing[m] for m in sorted(missing,key=int.bit_count)]
    profiles=[(p,score(p,missing)) for p in combinations_with_replacement(range(1,5),b)]
    sizes=sorted(m.bit_count() for m in missing)
    def rev(row):
        return [v for k,v in sorted(zip(sizes,row),key=lambda x:(x[0],-x[1]))]
    opposite=[rev(v) for _,v in profiles]
    best=(-1,)
    for i,(p,left) in enumerate(profiles):
        for j in range(i+1):
            tick("vector")
            val=sum(w*max(x,y) for w,x,y in zip(weights,left,opposite[j]))
            best=max(best,(val,p,profiles[j][0]))
    prob=F(best[0],4**a*12**b)
    print(a,prob,round(float(prob),7),best[1:],prob<F(602,729))
    return prob
for a in range(2,9):
    bound(a)
print(c,c.total())

