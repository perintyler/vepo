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
def simulate(w):
    hist=Counter()
    for live in range(64):
        u,a,m=63,0,0
        extra=0
        for j,x in enumerate(w):
            step('replay')
            s,buy=plan[u,N[a],m,w[j:]]
            assert not s&~u and not buy&~N[a] and not buy&m
            a|=s&live
            m|=buy|(N[s&live]&x)
            u^=s
            extra+=buy.bit_count()
        assert not u and a==live and m==N[a] and extra>=D[a]
        hist[extra-D[a]]+=1
    return hist
for k in (3,4,5,6):
    words=[(3,)+tail for tail in product(SIDE,repeat=k-1)]
    vals={w:fixed(63,0,0,w) for w in words}
    best=min(vals.values())
    first={}
    for w,v in vals.items():
        if v!=best:continue
        for s in subs(63):
            vec=[fixed(63^s,N[b],N[b]&3,w[1:]) for b in subs(s)]
            step('check',len(vec))
            if sum(vec)==best:
                first.setdefault(s,[]).append((w,vec))
    print('best',k,best-sum(D),{s:len(items) for s,items in first.items()})
    for s,items in first.items():
        if len({tuple(z) for _,z in items})>1:
            print('tie',s,items[:3])
            break
    if k==3:
        for s,items in first.items():
            for w,v in vals.items():
                if v==best:continue
                for b in subs(s):
                    opt=fixed(63^s,N[b],N[b]&3,items[0][0][1:])
                    alt=fixed(63^s,N[b],N[b]&3,w[1:])
                    if alt<opt:
                        print('switch',s,b,w,opt,alt,s.bit_count())
                        break
print(counts)
