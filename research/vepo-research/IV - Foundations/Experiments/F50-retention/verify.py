from collections import Counter
from itertools import product, permutations
from math import factorial,comb
from fractions import Fraction
if not __debug__:raise RuntimeError
events=Counter(reserve=6000)
def tick(name,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[name]+=n

def solve(parent,full=True):
    n=len(parent)-1
    children=[[i for i in range(1,n+1) if parent[i]==u] for u in range(n+1)]
    leaves=[i for i in range(1,n+1) if not children[i]]
    m=len(leaves)
    def path(i):
        return path(parent[i])+[i] if i else []
    paths={i:path(i) for i in leaves}
    # Two correlated source scenarios, one with alternating directories live,
    # one with a shared outage. Some file blobs unavailable as well.
    scenarios=[({i for i in range(1,n+1) if i%2},set(leaves)),
               (set(),{v for v in leaves if v%3})]
    def value(S):
        return sum(1 for d,b in scenarios for v in b if set(paths[v])<=d|S)
    gains={v:sum(len(set(paths[i])-d)>0 and
                 v==next(j for j in reversed(paths[i]) if j not in d)
                 for d,b in scenarios for i in b) for v in range(1,n+1)}

    def dp(v):
        # Select v, then fold optional child subtrees.
        tab={(0,0):(1,0)}
        for j in children[v]:
            sub=dp(j)
            updates=dict(tab)
            for (k,a),(count,gain) in tab.items():
                for (l,b),(num,val) in sub.items():
                    tick("join")
                    if a+b>1:continue
                    key=(k+l,a+b)
                    old,best=updates.get(key,(0,-1))
                    updates[key]=(old+count*num,max(best,gain+val))
            tab=updates
        if not v:return tab
        return {(k+1,a+int(not k and bool(children[v]))):(c,g+gains[v])
                for (k,a),(c,g) in tab.items()}
    optimum=dp(0)
    cmax=m*comb(m-1,(m-1)//2)
    best=0
    for c in range(n+1):
        hist=Counter()
        for order in permutations(leaves):
            tick("schedule")
            state=list(dict.fromkeys(v for i in order for v in paths[i]))[:c]
            hist[frozenset(state)]+=1
        assert len(hist)<=cmax
        best=max(best,len(hist))
        options=[(num,g) for (s,a),(num,g) in optimum.items() if s==c]
        assert sum(x for x,_ in options)==len(hist)
        assert value(set())+max(y for _,y in options)==max(value(s) for s in hist)
        for s,freq in hist.items():
            tick("state")
            assert all(parent[v]==0 or parent[v] in s for v in s)
            tips=[v for v in s if children[v] and s.isdisjoint(children[v])]
            assert len(tips)<=1
            k=len(s.intersection(leaves))
            p=Fraction(1,comb(m,k))
            if tips:
                p*=Fraction(sum(tips[0] in t for t in paths.values()),m-k)
            assert p==Fraction(freq,factorial(m))
            assert value(set())+sum(gains[v] for v in s)==value(s)
        if full:
            # Difference in retained node v can be exposed with just v held.
            signature={tuple(set(paths[i])<=(set(range(1,n+1))-{v})|s
                             for i in leaves for v in range(1,n+1)) for s in hist}
            assert len(signature)==len(hist)
    return best

for n in range(1,6):
    for p in product(*(range(i) for i in range(1,n+1))):
        tick("tree")
        solve((None,)+p)
    print("recursive",n,events.total(),flush=True)
for m in range(1,6):
    a=solve((None,)+(0,)*m+tuple(range(1,m+1)))
    assert a==m*comb(m-1,(m-1)//2)
    print("capacity",m,a)
print(events,events.total())

