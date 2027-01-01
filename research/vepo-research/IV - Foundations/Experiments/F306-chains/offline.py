from fractions import Fraction as Q
from itertools import product
from math import prod
from functools import cache

used=0
def reserve(n):
    global used
    assert used+n<=1500000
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
def intervals(s):
    return sum(v and (i==0 or not s[i-1]) for i,v in enumerate(s))

for n in range(2,8):
    w=[prod((p if x>>i&1 else 8-p) for i,p in enumerate(range(1,n+1))) for x in range(1<<n)]
    count=panels=peak=0
    for t in sorted(branches(0,n),key=str):
        P=list(paths(t))
        reserve((1<<n)*(1+len(P)))
        count+=1
        y=[f(t,x) for x in range(1<<n)]
        piv=[[int(y[x]!=y[x^(1<<i)]) for i in range(n)] for x in range(1<<n)]
        risk=[Q(sum(a*b for a,b in zip(col,w)),8**n) for col in zip(*piv)]
        cand=set()
        var=0
        for m,(path,parent) in enumerate(P,1):
            last=path[-1]
            cand.update(last[1:])
            lists=[[i for u in path if u[0]==op for i in u[1:] if type(i)==int] for op in range(2)]
            for row in piv:
                for L in lists:
                    z=intervals([row[i] for i in L])
                    peak=max(peak,z)
                    assert z<=1
                panels+=1
            if parent is None: continue
            cand.add(next(leaves(next(u for u in parent[1:] if u!=last))))
            r=min(risk[i] for i in cand)
            sub=sum(weight for x,weight in enumerate(w) if f(last,x))
            sub=Q(sub,8**n)
            ext=risk[last[1]]/prod(Q(i+1,8) if last[0] else Q(7-i,8) for i in last[2:])
            add=ext**2*sub*(1-sub)
            var+=add
            assert add>=r**3 and m*r**3<=var<=Q(1,4)
    print(n,count,panels,peak)
print("units",used)

