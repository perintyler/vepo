"""Latent profiles for early masks and later menu choices."""
from itertools import combinations_with_replacement as multisets, accumulate
from math import prod,comb
from fractions import Fraction as F
from collections import Counter
from functools import cache
from pathlib import Path
import json,sys
if not __debug__: raise RuntimeError
c=Counter(json.loads(Path("prior.json").read_text())) if Path("prior.json").exists() else Counter(reserve=5000)
def tick(key,n=1):
    if c.total()+n>170000: raise RuntimeError("aggregate")
    c[key]+=n

def profiles(n):
    return list(multisets(range(1,5),n))

@cache
def exact(p):
    tick("early")
    d=[0]*16
    d[15]=1
    for k in p:
        e=[0]*16
        for m in range(16):
            for i in range(k):
                e[m&~(1<<i)]+=d[m]*(12//k)
        d=e
    assert sum(d)==12**len(p)
    return tuple(d)

def bysize(d):
    return [tuple(sorted((v for m,v in enumerate(d) if m.bit_count()==j),reverse=True)) for j in range(5)]

@cache
def completion(p):
    tick("late")
    d=exact(p)
    return tuple(sum(d[j] for j in range(16) if m&j==0) for m in range(16))


from itertools import combinations
@cache
def elevate(p,b):
    if len(p)==b: return completion(p)
    tick("elevate")
    sub=[elevate(p[:j]+p[j+1:],b) for j in range(len(p))]
    return tuple(sum(entry) for entry in zip(*sub))



from math import factorial
# Independent inclusion-exclusion and direct subsampling.
@cache
def vector(p):
    tick("alternative")
    avoid=[]
    for m in range(16):
        avoid.append(prod(12-12//k*sum(m>>i&1 for i in range(k)) for k in p))
    return tuple(sum(v*(-1)**q.bit_count() for q,v in enumerate(avoid) if q&m==q) for m in range(16))

for b,n in [(3,5),(4,6),(5,7),(4,8),(6,6),(2,5)]:
    for p in profiles(n):
        tick("subsamples",comb(n,b))
        vals=tuple(sum(col)*factorial(n-b) for col in zip(*(vector(q) for q in combinations(p,b))))
        assert vals==elevate(p,b)
    print("checked",b,n,len(profiles(n)))
for a in (1,7):
    recovered=0
    from itertools import product
    for word in product(range(3),repeat=7):
        tick("trial")
        if a==1:
            covered={0}|{i+1 for i in word}
        else:
            covered=set(word)
            covered.add(3 if 2 in covered else 2)
        recovered+=len(covered)==4
    assert F(recovered,3**7)==F(602,729)
    print(a,recovered,3**7)
print(c,c.total())
with open(sys.argv[1],"x") as f:json.dump(c,f)

