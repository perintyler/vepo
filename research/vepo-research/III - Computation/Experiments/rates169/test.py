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
def pair(s,t,depth):
    @cache
    def rec(u,n,m,x,y,d):
        step('pair')
        left=fixed(u,n,m,x)
        right=fixed(u,n,m,y)
        if max(left,right)>=100000:return -1
        if d==0:return int(left!=right)
        assert x[0]==y[0]
        side=x[0]
        best=-1
        for fresh in subs(u):
            for buy in subs(n&side&~m):
                step('action2')
                a=b=buy.bit_count()<<u.bit_count()
                branches=[]
                for live in subs(fresh):
                    step('child2')
                    state=(u^fresh,n|N[live],m|buy|(N[live]&side))
                    a+=fixed(*state,x[1:])
                    b+=fixed(*state,y[1:])
                    if a>left or b>right:break
                    branches.append(state)
                else:
                    assert (a,b)==(left,right)
                    codes=[rec(*z,x[1:],y[1:],d-1) for z in branches]
                    if min(codes)>=0:best=max(best,max(codes))
                    if best==1:return 1
        return best
    return rec(63,0,0,s,t,depth)
def show(w):return ''.join('x' if s==3 else 'y' for s in w)
for k in range(3,7):
    vals={(3,)+tail:fixed(63,0,0,(3,)+tail) for tail in product(SIDE,repeat=k-1)}
    W=[w for w,v in vals.items() if v==min(vals.values())]
    print('best',k,min(vals.values())-sum(D),list(map(show,W)),flush=True)
    from itertools import combinations
    for x,y in combinations(W,2):
        r=next(i for i in range(k) if x[i]!=y[i])
        print(show(x),show(y),[pair(x,y,j) for j in range(1,r+1)],flush=True)
print(counts,fixed.cache_info())
