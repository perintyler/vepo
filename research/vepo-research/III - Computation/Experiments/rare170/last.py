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
    assert counts.total()+m<5000000
    counts[k]+=m
    assert counts['state']+counts['tree']+counts['next']<399990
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
from itertools import combinations
@cache
def successors(u,n,m,w):
    step('next')
    out=set()
    target=fixed(u,n,m,w)
    for s in subs(u):
        for buy in subs(n&w[0]&~m):
            step('test')
            z=buy.bit_count()<<u.bit_count()
            child=[]
            for a in subs(s):
                step('edge')
                b=(u^s,n|N[a],m|buy|(N[a]&w[0]))
                child.append(b)
                z+=fixed(*b,w[1:])
                if z>target:break
            else:
                assert z==target
                out.update(child)
    return sorted(out)
def explain(h,W,depth=''):
    u,n,m=h
    cost=tree(*h,W,False)
    if not W[0]:return
    for side in SIDE:
        sub=tuple(w[1:] for w in W if w[0]==side)
        if not sub:continue
        for s in subs(u):
            for buy in subs(n&side&~m):
                step('show')
                B=[(u^s,n|N[q],m|buy|(N[q]&side)) for q in subs(s)]
                step('showedges',len(B))
                v=(buy.bit_count()<<u.bit_count())+sum(tree(*t,sub,False) for t in B)
                if v==cost:
                    print(depth,h,cost,show((side,)),s,buy)
                    for t in B:
                        explain(t,sub,depth+' ')
                    return
    assert False
for h,f,k in [((29,0,0),(29,15,3),3),((31,0,0),(29,15,3),5)]:
    W=tuple(product(SIDE,repeat=k))
    Y=tuple(w for w in W if w.count(12)>=2)
    Z=tuple(w for w in W if w.count(3)>=2)
    for words in (W,Y,Z):
        print('test',h,len(words),tree(*h,words,False))
        u,n,m=h
        for side in SIDE:
            sub=tuple(w[1:] for w in words if w[0]==side)
            for s in subs(u):
                B=[(u^s,n|N[q],m|(N[q]&side)) for q in subs(s)]
                step('audit',len(B))
                v=sum(tree(*t,sub,False) for t in B)
                if v==tree(*h,words,False):
                    a=sum(tree(*t,tuple(product(SIDE,repeat=k-1)),False) for t in B)
                    print('argmin',show((side,)),s,v,a)
    print('filler',tree(*f,Y,True))
    explain(h,W if k==3 else Y)
print(counts)
