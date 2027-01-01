from collections import Counter
from math import inf
from itertools import permutations
from history import prefixes
from git_replay import git,TIP
from row_hint import certify,_dist,Answer

W=[(1,1),(7,3),(257,1),(3,7),(1,257)]
names=['old','none','chain','tree','mask','exact']
work=Counter()

def lower(g,I,P,ds,s):
    t=1-s
    d=ds[s]
    near={p:d.get(p,inf)+1 for p in P}
    m=min(near.values())
    # Following t's forced chain disallows every pending endpoint reached by t.
    chain=set()
    v=I[t]
    while True:
        chain.add(v)
        if len(g[v])!=1:
            break
        v=g[v][0]
    away=min((near[p] for p in P if p not in ds[t]),default=inf)
    # Euler intervals in a first-discovery tree, with two outside minima.
    children={v:[] for v in ds[t]}
    seen={I[t]}
    for v in ds[t]:
        for y in g[v]:
            if y not in seen:
                children[v].append(y)
                seen.add(y)
    order=[]
    def visit(v):
        l=len(order)
        order.append(v)
        for y in children[v]:
            visit(y)
        spans[v]=l,len(order)
    spans={}
    visit(I[t])
    before=[away]
    for v in order:
        before.append(min(before[-1],near.get(v,inf)))
    after=[inf]
    for v in reversed(order):
        after.append(min(after[-1],near.get(v,inf)))
    tree={v:min(before[l],after[len(order)-r]) for v,(l,r) in spans.items()}
    return m, {v:away for v in chain},tree

def trial(g,I,P,W,c):
    work['prefix_vertices']+=len(g)
    assert work['prefix_vertices']<=5000000
    ds=tuple(_dist(g,i) for i in I)
    edges=sum(sum(len(g[v]) for v in d) for d in ds)
    heads=tuple(x for j,x in enumerate(I) if x not in ds[1-j])
    obs={v:row for v,row in g.items() if v not in P}
    ex=[certify(obs,I,w) for w in W]
    if len(heads)==2 and any((p in ds[0])!=(p in ds[1]) for p in P):
        assert not any(ex)
        return [(None,[False]*6) for w in W],edges
    vals=[lower(g,I,P,ds,s) for s in range(2)]
    near=[r[0] for r in vals]
    def score(w):
        a,b=w
        best=min(((a*ds[0][x]+b*ds[1][x],x) for x in ds[0].keys()&ds[1].keys()),default=(inf,None))
        z,key=best
        ok=[z<min(a*near[0],b*near[1])]+[z<a*near[0]+b*near[1]]*4
        if ok[1]:
            for s in range(2):
                m,chain,tree=vals[s]
                for x,y in ds[1-s].items():
                    if x==key or x in heads:
                        continue
                    def threatens(h):
                        return (w[s]*h+w[1-s]*y,x)<best
                    if threatens(m):
                        ok[1]=False
                        if threatens(chain.get(x,m)):
                            ok[2]=False
                        if threatens(tree.get(x,m)):
                            ok[3]=False
                            blocked=_dist(g,x)
                            if any(p not in blocked and threatens(ds[s].get(p,inf)+1) for p in P):
                                ok[4]=False
        assert ok==sorted(ok),(ok,I,P,g)
        return key,ok
    plan,usable=score((1,1)) if len(heads)==2 else (None,[True]*5)
    out=[]
    for w,answer in zip(W,ex):
        raw,good=score(w)
        flags=[x and y for x,y in zip(good,usable)]+[answer is not None]
        truth=Answer(heads,plan,raw)
        assert flags==sorted(flags) and (not answer or answer==truth),(g,I,P,w,answer,flags,truth)
        out.append((truth,flags))
        c[tuple(map(int,flags))]+=1
    return out,edges

def small():
    c=Counter()
    for ids in [(0,1,2,3),(3,2,1,0),(1,3,0,2)]:
        for bits in range(64):
            mask=iter((bits>>j)&1 for j in range(6))
            g={v:tuple(y for y in ids[:j] if next(mask)) for j,v in enumerate(ids)}
            sinks=[x for x in g if not g[x]]
            for ps in range(1,1<<len(sinks)):
                p={x for j,x in enumerate(sinks) if ps>>j&1}
                for I in permutations(ids,2):
                    trial(g,I,p,W,c)
                    work['small']+=5
    print('small',work,c,flush=True)
    assert work['small']<=50000

def real():
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    print('history',TIP,len(ids),flush=True)
    for label,order in [('natural',tuple),('reverse',lambda a:tuple(reversed(a))),('sorted',lambda a:tuple(sorted(a)))]:
        g={ids[v]:order(tuple(ids[y] for y in row)) for v,*row in raw}
        totals=[Counter() for _ in W]
        for I in g.values():
            if len(I)!=2:
                continue
            truth=[certify(g,I,w) for w in W]
            done=set()
            for cost,h,p in prefixes(g,I):
                if p is None:
                    for k,c in enumerate(totals):
                        c['calls']+=1
                        c['baseline']+=cost
                        for name in names:
                            if (name,k) not in done:
                                c[name]+=cost
                    break
                if len(p)<2 or sum(map(len,h.values()))>4*cost:
                    continue
                trials,edges=trial(h,I,p,W,Counter())
                for k,(resp,passes) in enumerate(trials):
                    c=totals[k]
                    for name,accept in zip(names,passes):
                        if (name,k) in done:
                            continue
                        c['edges_'+name]+=edges
                        c['tests_'+name]+=1
                        if accept:
                            assert resp==truth[k]
                            done.add((name,k))
                            c[name]+=cost
        for w,c in zip(W,totals):
            print(label,w,*[c[x] for x in ['calls','baseline']+names],*[c['edges_'+x] for x in names],*[c['tests_'+x] for x in names],flush=True)
    print(work)
if __name__=='__main__':
    small()
    real()
