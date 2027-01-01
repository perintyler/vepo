from menu import *
from functools import lru_cache
from itertools import combinations
from fractions import Fraction

def dot(u,v):return sum(x*y for x,y in zip(u,v))

def check(a):
    menu=rows(a)
    flat=[(tuple(t for r in row for t in r),row) for row in menu]
    def maxscore(early):
        tick("coefficient")
        w=tuple(v for row in bysize(early) for v in row)
        return max(dot(w,r) for r,_ in flat)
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

    limit=12**8*602
    @cache
    def inspect(p):
        v=maxscore(coef(p))
        return (v*729>prod(sum(t)//12 for t in p)*limit,v)

    def walk(V,depth):
        tick("simplex")
        bad=[]
        for p in multisets(sorted(V),a):
            above,v=inspect(p)
            if above:
                if p[0]==p[-1]:
                    return ("vertex",p[0],float(F(v,12**(8-a)*sum(p[0])**a)))
                bad.append(p)
        if not bad:return None
        if depth>=14:return ("deep",V)
        (x,y),_=Counter(e for p in bad for e in combinations(p,2) if e[0]!=e[1]).most_common(1)[0]
        s=max(sum(x),sum(y))
        mid=tuple(u*(s//sum(x))+v*(s//sum(y)) for u,v in zip(x,y))
        for z in (x,y):
            ans=walk(tuple(q if q!=z else mid for q in V),depth+1)
            if ans:return ans
    result=walk(initial,0)
    print(a,result,inspect.cache_info(),c.total(),flush=True)

tick("earlier_pairs",7000)
for a in range(2,8):
    check(a)
finish()

