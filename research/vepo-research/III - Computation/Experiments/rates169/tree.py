from functools import cache
from collections import Counter
from grid import matching
ROWS=(5,5,6,9,10,10)
FULL=63
SIDE=(3,12)
def subs(x):
    a=x
    while True:
        yield a
        if not a:break
        a=(a-1)&x
def ids(x):return [j for j in range(6) if x>>j&1]
N=[]
D=[]
for a in range(64):
    b=0
    for i in ids(a):b|=ROWS[i]
    N.append(b)
    D.append(b.bit_count()-len(matching([ROWS[i] for i in ids(a)])))
low={(u,a):min(D[a|s] for s in subs(u)) for u in range(64) for a in subs(FULL^u)}
counts=Counter()
INF=(1000000,1000000)
plan={}
from itertools import product
def step(k,m=1):
    counts[k]+=m
    assert counts.total()<5000000
@cache
def fixed(u,need,m,w):
    step('state')
    assert fixed.cache_info().currsize<400000
    if not w:return 100000 if u or need&~m else 0
    # Every class incident on a yet-untested row remains possible.
    for side in SIDE:
        if side not in w and (N[u]|need)&~m&side:return 100000
    side=w[0]
    rest=w[1:]
    buy=0 if side in rest else side&need&~m
    best=100000
    for s in subs(u):
        step('action')
        cost=buy.bit_count()<<u.bit_count()
        for b in subs(s):
            step('outcome')
            cost+=fixed(u^s,need|N[b],m|buy|(N[b]&side),rest)
            if cost>=best:break
        else:
            best=cost
            plan[u,need,m,w]=s,buy
    return best
def show(w):return ''.join('x' if s==3 else 'y' for s in w)
@cache
def tree(u,n,m,words,filler):
    step('tree')
    if not words[0]:
        return 100000 if u or n&~m else 0
    results=[]
    for side in sorted({w[0] for w in words}):
        sub=tuple(w[1:] for w in words if w[0]==side)
        best=100000
        for fresh in subs(u):
            for buy in subs(n&side&~m):
                step('controls')
                price=buy.bit_count()<<u.bit_count()
                branches=[(u^fresh,n|N[live],m|buy|(N[live]&side)) for live in subs(fresh)]
                if filler:
                    ok=True
                    for tail in sub:
                        step('joint',len(branches))
                        if price+sum(fixed(*v,tail) for v in branches)!=fixed(u,n,m,(side,)+tail):
                            ok=False
                            break
                    if not ok:continue
                for v in branches:
                    step('expansion')
                    price+=tree(*v,sub,filler)
                    if price>=best:break
                else:
                    best=price
            if filler and best<100000:break
        results.append(best)
    return max(results) if filler else min(results)
for k in (5,6):
    vals={(3,)+tail:fixed(63,0,0,(3,)+tail) for tail in product(SIDE,repeat=k-1)}
    W=tuple(w for w,v in vals.items() if v==min(vals.values()))
    base=min(vals.values())
    print('all',k,base,tree(63,0,0,W,True),tree(63,0,0,W,False),counts,flush=True)
    print(tree.cache_info())
