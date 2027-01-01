from itertools import product
from random import Random
rng=Random(170)
units=patches=0
def tick(k):
    global units
    units+=k
    assert units<310000
def trial(g,m):
    global patches
    n=len(g)
    allx=set(range(m))
    known=[{} for _ in g]
    live=set(range(n))
    def audit():
        dom=[]
        out=[]
        fixed=[]
        for v,cs in enumerate(g):
            d=list(product(*(out[c] for c in cs)))
            tick(len(d))
            dom.append(d)
            free=[x for x in d if x not in known[v]]
            assert bool(free)==(v in live)
            y=allx if free else {known[v][x] for x in d}
            ready=not free and all(fixed[c] for c in cs)
            assert len(y)==(1 if ready else m)
            out.append(y)
            fixed.append(ready)
        return dom,out,fixed
    dom,out,fixed=audit()
    while live:
        retire={i for i in live if rng.randrange(3)==0} or {rng.choice(sorted(live))}
        ask=[]
        done=[]
        for v,cs in enumerate(g):
            unseen=set(dom[v])-known[v].keys()
            q=unseen.copy()
            if v in live-retire:
                q.remove(rng.choice(sorted(q)))
                if rng.randrange(2):q={x for x in q if rng.randrange(2)}
            ask.append(q)
            done.append(v not in live-retire and all(done[c] for c in cs))
            tick(len(q)+1)
        def force(v,target=None):
            global patches
            if fixed[v]:return
            cs=g[v]
            x=None
            if v in live-retire:
                x=min(set(dom[v])-known[v].keys()-ask[v])
            elif done[v]:
                if target is None:target=rng.randrange(m)
                if v in retire:
                    x=min(ask[v])
                else:
                    x=next(z for z in dom[v] if sum(z)%m==target)
            for j,c in enumerate(cs):
                force(c,None if x is None else x[j])
            for z in ask[v]:
                known[v][z]=sum(z)%m
            if v in retire and done[v]:
                patches+=known[v][x]!=target
                known[v][x]=target
        force(n-1)
        live-=retire
        dom,out,fixed=audit()
    assert all(fixed)
for m in (2,3):
    for g in (((),(),(),(),(0,1),(2,3),(4,5)),((),(),(0,),(1,),(),(2,3,4),(5,))):
        for _ in range(70):trial(g,m)
print('traces',280,'patches',patches,'units',units)

