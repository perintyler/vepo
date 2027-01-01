from functools import cache
from itertools import product,combinations
used=0
def reserve(n):
    global used
    assert used+n<=1500000
    used+=n

def funcs(n,y=()):
    x=len(y)
    if x==1<<n:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(n) if x>>j&1):
        yield from funcs(n,y+(0,))
    yield from funcs(n,y+(1,))
def terms(y):
    a=list(y)
    for j in range(len(y).bit_length()-1):
        for x in range(len(y)):
            if x>>j&1:a[x]-=a[x^(1<<j)]
    return {x for x,z in enumerate(a) if z}
def score(y,w=None):
    n=len(y).bit_length()-1
    reserve(3**n)
    @cache
    def dp(u,x):
        if not u&(u-1):
            return (y[x]!=y[x|u])*(w[x]+w[x|u] if w else 1)
        return min(dp(u^i,x)+dp(u^i,x|i) for i in (1<<j for j in range(n)) if u&i)
    return dp((1<<n)-1,0)
n=4
T=tuple(int((x&1)*2+(x>>1).bit_count()>=3) for x in range(16))
for y in funcs(n):
    reserve(16**2)
    S=terms(y)
    wanted={r for r in range(1,16) if any(r&t==r and t!=r for t in S)}
    need=set()
    for u in range(16):
        g=[y[x|u]-y[x&~u] for x in range(16)]
        need.update(terms(g)-{0})
    assert need==wanted
    if any(all(y[x|i]==y[x&~i] for x in range(16)) for i in (1,2,4,8)):continue
    for i in (1,2,4,8):
        assert any(y[x|i|j]-y[x|j]!=y[x|i]-y[x] for j in (1,2,4,8) if j!=i for x in range(16) if not x&(i|j))
print("fixed and switch ok",sorted(terms(T)),score(T))
for i in (1,2,4,8):
    scores=[score(T,[8+s*(-1)**((x&~i).bit_count()) for x in range(16)]) for s in (-1,0,1)]
    print(i,scores)
    assert scores[0]+scores[2]<2*scores[1]
def compose(f,gs):
    n=sum(len(g).bit_length()-1 for g in gs)
    def at(x):
        u=0
        for j,g in enumerate(gs):
            u|=g[x&(len(g)-1)]<<j
            x//=len(g)
        return f[u]
    z=tuple(map(at,range(1<<n)))
    want=score(f)
    for g in gs:want*=score(g)
    assert score(z)==want
    return want
for f,g,h in product(funcs(2),repeat=3):compose(f,(g,h))
for f in funcs(2):print(f,compose(f,(T,T)))
print("units",used)

