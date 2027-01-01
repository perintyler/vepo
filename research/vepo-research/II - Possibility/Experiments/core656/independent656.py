from trace656 import *
from pathlib import Path

def coredata():
    saved=Path(__file__).with_name('main.log').read_text().splitlines()
    known={tuple(p):set(map(tuple,rows)) for p,rows in (json.loads(s[5:]) for s in saved if s.startswith('core '))}
    for p,V,F,G,D,raw in data():
        if p not in known:continue
        K=chunks(raw)
        E=Frontier(F,G,D,K)
        plan=rename(E,lambda t:t)
        B=known[p]
        T=set(F)-B
        assert B<=set(F) and all(not scope(r)&pin(plan) for r in T)
        assert verify(plan,sorted(B),G,D,K,Work())
        yield p,V,B,T,G,D,K,plan

def candidates(V,B,T,w):
    F=sorted(B|T)
    x=model(V,F,(),[],Work())
    assert valid(x,F)
    negatives={i for i in V if not x[i]}
    by=defaultdict(set)
    for r in F:
        for t in r:by[abs(t)].add(r)
    lose={}
    def damaged(M):
        for r in set().union(*(by[i] for i in M)):
            w.charge('cofactors',len(r))
            if not any((x[abs(t)]^(abs(t) in M))==(t>0) for t in r):yield r
    for r in sorted(T):
        S=frozenset(abs(t) for t in r if x[abs(t)]==(t>0))
        if not S:continue
        fail=set(damaged(S))
        if r not in fail or not fail.isdisjoint(B):continue
        lose[r]=S,fail-{r}
    return x,lose

def greedy(lose,w):
    edges={r:set() for r in lose}
    for r,(S,fail) in lose.items():
        for s in fail:
            if s in edges:
                edges[r].add(s)
                edges[s].add(r)
                w.charge('adjacency',2,2000000)
    chosen=set()
    while edges:
        w.charge('order',len(edges))
        r=min(edges,key=lambda t:(len(edges[t]),t))
        chosen.add(r)
        for s in edges[r]|{r}:
            for q in edges[s]:edges[q].discard(s)
            del edges[s]
    return chosen

def independent(p,V,B,T,G,D,K,plan):
    w=Work()
    x,lose=candidates(V,B,T,w)
    single={r for r in lose if not lose[r][1]}
    chosen=greedy(lose,w)
    assert single<=chosen or len(chosen)>=len(single)
    used=set().union(*(scope(r) for r in B))
    packed=[]
    for r in sorted(T,key=lambda r:(len(r),r)):
        if not used&scope(r):
            packed.append(r)
            used.update(scope(r))
    excluded=set().union(*(lose[r][1] for r in chosen))
    assert excluded<=T and chosen.isdisjoint(excluded)
    remain=T-excluded
    assert chosen<=remain
    for r in sorted(chosen):
        S=lose[r][0]
        w.charge('verify',len(B)+len(remain))
        z=toggle(x,S)
        assert valid(z,B) and not valid(z,[r]) and valid(z,remain-{r})
    print('count',p,len(B),len(T),len(lose),len(single),len(packed),len(chosen),len(excluded),len(remain)-len(chosen),dict(w))
    print('witness',json.dumps([p,hex(sum(1<<i for i in x if x[i])),sorted(excluded),[[r,sorted(lose[r][0])] for r in sorted(chosen)]]))
if __name__=='__main__':
    for args in coredata():independent(*args)
