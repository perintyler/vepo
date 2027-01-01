from random import Random
from functools import cache
from itertools import product
from math import gcd,lcm
from fractions import Fraction as F
rng=Random(206)
bits=tuple(1<<i for i in range(6))
def subs(m):
    initial=m
    while m:
        yield m
        m=(m-1)&initial
@cache
def rows(mask,val):
    return tuple(tuple(t|s for s in (0,*subs(val))) for t in subs(63^mask) if t.bit_count()>=3)
def solve(leaves):
    piv={}
    for face in leaves:
        for row in rows(*face):
            r=dict.fromkeys(row,1)
            while r:
                k=min(r)
                if k not in piv:
                    piv[k]=r
                    break
                a,b=r[k],piv[k][k]
                r={j:w for j in r.keys()|piv[k].keys() if (w:=b*r.get(j,0)-a*piv[k].get(j,0))}
    v=[0]*64
    for k in range(63,0,-1):
        if k.bit_count()<3:continue
        if k in piv:
            v[k]=F(-sum(v[j]*w for j,w in piv[k].items()),piv[k][k])
        else:v[k]=rng.choice([-1,0,1])
    m=lcm(*(a.denominator for a in v))
    return [int(a*m) for a in v]
def fork(F,p):
    mask,val=F.pop(p)
    b=rng.choice([b for b in bits if not mask&b])
    F.extend([(mask|b,val),(mask|b,val|b)])
def shapes():
    deep=[(0,0)]
    for _ in range(4):
        fork(deep,-1)
        if rng.randrange(2):deep[-2:]=deep[-2:][::-1]
    for _ in range(rng.randrange(3)):
        fork(deep,rng.choice([j for j,(m,v) in enumerate(deep) if m.bit_count()<4]))
    shallow=[(0,0)]
    for _ in range(7):fork(shallow,0)
    return deep+shallow

@cache
def signs(m,a):
    return [(i,j,[i|j]+[(i|j|s) for s in subs(a)]) for i in bits if not m&i for j in bits if j>i and not m&j]
def check(v,m,a):
    for r in rows(m,a):
        if sum(v[j] for j in r):return False
    adj={}
    for i,j,r in signs(m,a):
        x=sum(v[j] for j in r)
        if x:
            adj.setdefault(i,[]).append((j,x>0))
            adj.setdefault(j,[]).append((i,x>0))
    color={}
    for i in adj:
        if i in color:continue
        color[i]=False
        todo=[i]
        while todo:
            u=todo.pop()
            for j,b in adj[u]:
                c=color[u]^b
                if j in color:
                    if color[j]!=c:return False
                else:
                    color[j]=c
                    todo.append(j)
    return True
def conflict(v):
    @cache
    def ok(m,a):
        return check(v,m,a)
    @cache
    def least(m,a,d):
        if ok(m,a):return 1
        if not d:return 99
        return min(least(m|b,a,d-1)+least(m|b,a|b,d-1) for b in bits if not b&m)
    return least(0,0,3),least(0,0,4)
kept=0
for k in range(20000):
    ps=shapes()
    v=solve(ps)
    for _ in range(4):
        for i in range(64):
            if i.bit_count()==2:v[i]=rng.choice([-1,0,0,0,0,1])
        if all(check(v,*p) for p in ps):
            kept+=1
            a,b=conflict(v)
            if a>b:
                print(k,a,b,ps,[(i,c) for i,c in enumerate(v) if c],flush=True)
                raise SystemExit
    if k%2000==1999:print(k,kept,flush=True)
