from bounds import *
from itertools import combinations
@cache
def elevate(p,b):
    if len(p)==b: return completion(p)
    tick("elevate")
    sub=[elevate(p[:j]+p[j+1:],b) for j in range(len(p))]
    return tuple(sum(entry) for entry in zip(*sub))

def undominated(rows):
    seen=[]
    high=sum(1<<(64*i+63) for i in range(16))
    for row in sorted(set(map(tuple,rows)),reverse=True):
        tick("dominance")
        z=sum(v<<(64*i) for i,v in enumerate(t for r in row for t in accumulate(r)))
        assert max(sum(r) for r in row)<2**63
        if not any((x-z)&high==high for x in seen):
            seen.append(z+high)
            yield row

def pairs(arms):
    for i,left in enumerate(arms):
        for right in arms[:i+1]:
            tick("elevatedpair")
            yield tuple(tuple(sorted(x+y,reverse=True)[:len(x)]) for x,y in zip(left,right))

def rows(a):
    b=8-a
    n=b+5
    arms=list(undominated(bysize(elevate(p,b)) for p in profiles(n)))
    print(a,"arms",len(arms),flush=True)
    return list(undominated(pairs(arms)))
def dot(u,v):return sum(x*y for x,y in zip(u,v))

def check(a):
    menu=rows(a)
    scale=prod(range(9-a,14-a))
    print('menu',len(menu),flush=True)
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

    limit=scale*12**8*602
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
                    return ("vertex",p[0],float(F(v,scale*12**(8-a)*sum(p[0])**a)))
                bad.append(p)
        if not bad:return None
        if depth>=12 or inspect.cache_info().misses>5000:return ("deep",V)
        (x,y),_=Counter(e for p in bad for e in combinations(p,2) if e[0]!=e[1]).most_common(1)[0]
        x,y=max((e for p in bad for e in combinations(p,2) if e[0]!=e[1]),key=lambda z:sum(abs(i/sum(z[0])-j/sum(z[1])) for i,j in zip(*z)))
        s=max(sum(x),sum(y))
        mid=tuple(u*(s//sum(x))+v*(s//sum(y)) for u,v in zip(x,y))
        for z in (x,y):
            ans=walk(tuple(q if q!=z else mid for q in V),depth+1)
            if ans:return ans
    result=walk(initial,0)
    print(a,result,inspect.cache_info(),c.total(),flush=True)

tick("extra",1000)
for a in [5,4,3]:
    check(a)
finish()

