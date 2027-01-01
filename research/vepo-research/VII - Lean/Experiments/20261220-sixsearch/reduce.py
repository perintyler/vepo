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

v=[0]*64
for i,c in [(5, 1), (13, -1), (14, 1), (17, 1), (18, -1), (25, -1), (26, -1), (27, 1), (28, -1), (29, 1), (36, -1), (41, 1), (42, -1), (45, 1), (46, -1), (49, 1), (52, -1), (57, 1), (58, 1), (59, -1), (60, 1), (61, -1)]:
    v[i]=c

def vals(v):
    return [sum(v[j] for j in subs(i)) for i in range(64)]
def stats(v):
    t=vals(v)
    return sum(a!=0 for a in v), min(sum(abs(a-b) for a in t) for b in set(t))

if __name__=="__main__":
    print(stats(v),conflict(v),vals(v))
    best=v[:]
    for _ in range(30):
        t=v[:]
        ks=[i for i,a in enumerate(t) if a]
        rng.shuffle(ks)
        for i in ks:
            t[i]=0
            a,b=conflict(t)
            if a<=b or a>8:t[i]=v[i]
        if stats(t)<stats(best):
            best=t
            print(stats(t),conflict(t),[(i,c) for i,c in enumerate(t) if c],vals(t),flush=True)

