from fractions import Fraction as Q
from itertools import product
from functools import cache
from math import ceil

def masks(n):
    return sorted({tuple(x[i]*x[i+1] for i in range(n)) for x in product([0,1],repeat=n+1)})
tasks = [(n,masks(n)) for n in range(1,7)]
bound = sum(n*len(a)**2 + (ceil(n/3)*len(a)**3 if n<=5 else 0) for n,a in tasks)
print("reserve",bound,flush=True)
assert bound<=120000
def dot(a,b): return sum(x*y for x,y in zip(a,b))

def shrink(rows,queries):
    cols = [tuple([1]+[dot(row,q) for q in queries]) for row in rows]
    # Pick a column surviving ceil(N/(q+1))-1 extractions.
    k = ceil(len(rows)/(len(queries)+1))
    groups = []
    live = list(range(len(rows)))
    for _ in range(k-1):
        pivots = {}
        taken = []
        for i in live:
            v = list(cols[i])
            w = [Q(i==j) for j in range(len(rows))]
            for j in range(len(v)):
                if not v[j]:continue
                if j not in pivots:
                    a = Q(1,v[j])
                    pivots[j] = ([a*x for x in v],[a*x for x in w])
                    taken.append(i)
                    break
                a,b = pivots[j]
                w = [x-v[j]*y for x,y in zip(w,b)]
                v = [x-v[j]*y for x,y in zip(v,a)]
        groups.append(pivots)
        live = [i for i in live if i not in taken]
    i = live[0]
    out = [rows[i]]
    for pivots in groups:
        v = list(cols[i])
        w = [Q(0)]*len(rows)
        for j in range(len(v)):
            if v[j]:
                a,b = pivots[j]
                w = [x+v[j]*y for x,y in zip(w,b)]
                v = [x-v[j]*y for x,y in zip(v,a)]
        assert not any(v)
        out.append(tuple(dot(w,c) for c in zip(*rows)))
    assert all(sum(row)==1 for row in out)
    assert all(sum(x!=0 for x in c)<=1 for c in zip(*out))
    assert all(len({dot(q,row) for row in out})==1 for q in queries)
    return out
for n,A in tasks:
    rows = [tuple(Q(i==j) for j in range(n)) for i in range(n)]
    for qs in product(A,repeat=2):
        out = shrink(rows,qs)
        if n<=5:
            for q in A:
                out2 = shrink(out,[q])
                assert len(out2)==ceil(n/6)
                assert all(len({dot(z,row) for row in out2})==1 for z in qs)
    print("edges",n,len(A),flush=True)
@cache
def cap(r,b):
    if not r: return 1
    return max((j+1)*cap(r-1,b-j) for j in range(b+1))
def law(r,b):
    a,v = divmod(b,r)
    return (1+a)**(r-v)*(2+a)**v
for r in range(1,8):
    for b in range(24):
        assert law(r,b)==cap(r,b)
for n in range(1,9):
    for marks in product((0,1),repeat=n-1):
        z = (0,)+marks+(1,)
        for r in range(1,5):
            b = next(i for i in range(n) if law(r,i)>=n)
            lo,hi = 0,n
            a,v = divmod(b,r)
            for i in range(r):
                parts = min(hi-lo,1+a+(i<v))
                pts = [lo+(hi-lo)*j//parts for j in range(parts+1)]
                lo,hi = next((u,t) for u,t in zip(pts,pts[1:]) if z[u]==0 and z[t]==1)
            assert hi-lo==1
    for j in range(n):
        def h(x): return 1+int(all(x[j:]))
        assert h([1]*(n+1))*h([0]*(n+1))!=h([1]*n+[0])*h([0]*n+[1])
print("cap, arbitrary marks, common last cut confirmed")
