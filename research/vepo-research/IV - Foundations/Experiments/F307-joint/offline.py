from fractions import Fraction as Q
from itertools import product
from math import prod
from functools import cache

used=0
def reserve(n):
    global used
    assert used+n<=1700000
    used+=n

@cache
def trees(lo,hi,op):
    if hi==lo+1:
        return (lo,)
    return tuple((op,)+(u[1:] if type(u)==tuple and u[0]==op else (u,))+
                 (v[1:] if type(v)==tuple and v[0]==op else (v,))
                 for i in range(lo+1,hi)
                 for u in branches(lo,i) for v in branches(i,hi))
def branches(lo,hi):
    return set(trees(lo,hi,0)+trees(lo,hi,1))

def paths(t,parent=None,above=()):
    if type(t)==int: return
    inner=[u for u in t[1:] if type(u)==tuple]
    if not inner:
        yield above+(t,),parent
    for u in inner: yield from paths(u,t,above+(t,))
def leaves(t):
    if type(t)==int: yield t
    else:
        for u in t[1:]: yield from leaves(u)
def f(t,x):
    if type(t)==int: return (x>>t)&1
    return (all if t[0] else any)(f(u,x) for u in t[1:])
from itertools import combinations
def segments(t):
    inner=[u for u in t[1:] if type(u)==tuple]
    here=tuple((i,t[0]) for i in t[1:] if type(i)==int)
    if len(inner)!=1:
        return [here]+[s for u in inner for s in segments(u)]
    a,*rest=segments(inner[0])
    nextinner=sum(type(i)==tuple for i in inner[0][1:])
    if nextinner==1: return [here+a]+rest
    return [here,a]+rest

for n in range(2,7):
    w=[prod((p if x>>i&1 else 8-p) for i,p in enumerate(range(1,n+1))) for x in range(1<<n)]
    nt=tests=distinct=step=0
    for t in sorted(branches(0,n),key=str)[::5 if n==6 else 1]:
        y=[f(t,x) for x in range(1<<n)]
        P=list(paths(t))
        cand=set()
        for path,parent in P:
            v=path[-1]
            cand.update(v[1:])
            if parent: cand.add(next(leaves(next(u for u in parent[1:] if u!=v))))
        nt+=1
        seg=segments(t)
        assert len(seg)<=4*len(P)
        for k in range(1,n//2+1):
            B=list(combinations(range(n),k))
            reserve(len(B)*(1<<n))
            for x in range(1<<n):
                marks=[tuple(i for i,g in s if (x>>i&1)!=g)[:k+1] for s in seg]
                seen={}
                for U in B:
                    u=sum(1<<i for i in U)
                    key=tuple((j,g,sum(a<p for a in active),p in active) for j,s in enumerate(seg)
                              for active in [[l for l,(a,_) in enumerate(s) if a in marks[j]]]
                              for p,(i,g) in enumerate(s) if i in U)
                    value=y[x&~u],y[x|u]
                    assert seen.setdefault(key,value)==value
                    tests+=1
                distinct+=len(seen)
        for j in range(min(2,n//2)):
            for U in combinations(range(n),j):
                reserve((1<<n)*(1+len(cand)))
                if len(P)<=2*j or len(P)==1: continue
                step+=1
                u=sum(1<<i for i in U)
                def mass(i):
                    return Q(sum(w[x]*(int(y[x&~u]!=y[(x&~u)^(1<<i)])+
                                       int(y[x|u]!=y[(x|u)^(1<<i)])) for x in range(1<<n)),8**n)
                r=min(mass(i) for i in cand-set(U))
                assert (len(P)-2*j)*r**3<=2
    print(n,nt,tests,distinct,step)
print("units",used)

