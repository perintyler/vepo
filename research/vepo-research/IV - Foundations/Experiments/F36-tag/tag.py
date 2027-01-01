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


from operator import mul

def tagged(row,tag):
    return tuple(tuple(sorted((v for m,v in enumerate(row)
                      if m.bit_count()==j and (m>>tag)&1==x),reverse=True))
                 for j in range(5) for x in (0,1))

def prune(rows):
    kept=[]
    high=sum(1<<(64*i+63) for i in range(16))
    for row in sorted(set(rows),reverse=True):
        tick("profile")
        z=sum(v<<(64*i) for i,v in enumerate(t for r in row for t in accumulate(r)))
        assert max(sum(r) for r in row)<2**63
        if not any((x-z)&high==high for x in kept):
            kept.append(z+high)
            yield row

def check(a,extra):
    b=8-a
    n=b+extra
    scale=prod(range(b+1,n+1))
    arms=list(prune(tagged(elevate(p,b),tag) for p in profiles(n) for tag in range(4)))
    print("a",a,"extra",extra,"arms",len(arms),flush=True)
    tick("pair",len(arms)*(len(arms)+1)//2)
    candidates=set()
    for j,left in enumerate(arms):
        for right in arms[:j+1]:
            candidates.add(tuple(v for x,y in zip(left,right) for v in sorted(x+y,reverse=True)[:len(x)]))
    rows=sorted(candidates,reverse=True)
    print("rows",len(rows),c.total(),flush=True)
    # At orderly vertices V, each prefix draw weighted in units of 12.
    initial=tuple(tuple((12//k if j<k else 0) for j in range(4)) for k in range(1,5))
    @cache
    def coef(verts):
        if not verts: return ((0,)*15+(1,))
        v=verts[-1]
        d=coef(verts[:-1])
        out=[0]*16
        for i in range(4):
            if v[i]:
                for m,x in enumerate(d):
                    out[m&~(1<<i)]+=x*v[i]
        return tuple(out)

    limit=scale*12**8*602

    @cache
    def inspect(p):
        tick("coefficient")
        w=tuple(v for row in tagged(coef(p),3) for v in row)
        bound=prod(sum(t)//12 for t in p)*limit
        for r in rows:
            score=sum(map(mul,r,w))
            if score*729>bound:
                return (True,score)
        return (False,0)
    def walk(V,depth):
        tick("simplex")
        bad=[]
        for p in multisets(sorted(V),a):
            above,v=inspect(p)
            if above:
                if p[0]==p[-1]:
                    return ("vertex",p[0],float(F(v,scale*12**(8-a)*sum(p[0])**a)))
                bad.append(p)
        if not bad:return None
        if depth>=18 or inspect.cache_info().misses>5000:return ("deep",V)
        (x,y),_=Counter(e for p in bad for e in combinations(p,2) if e[0]!=e[1]).most_common(1)[0]
        x,y=max((e for p in bad for e in combinations(p,2) if e[0]!=e[1]),key=lambda z:sum(abs(i/sum(z[0])-j/sum(z[1])) for i,j in zip(*z)))
        s=max(sum(x),sum(y))
        mid=tuple(u*(s//sum(x))+v*(s//sum(y)) for u,v in zip(x,y))
        for z in (x,y):
            ans=walk(tuple(q if q!=z else mid for q in V),depth+1)
            if ans:return ans
    result=walk(initial,0)
    print(a,result,inspect.cache_info(),c.total(),flush=True)


for a in [5,4,3]:
    check(a,2)
print(c,c.total())
with open(sys.argv[1],"x") as f:json.dump(c,f)

