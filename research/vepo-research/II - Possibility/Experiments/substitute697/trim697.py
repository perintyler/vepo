from accept697 import *
def trim(p,opts):
    w=Work()
    D=p.callers.keys()
    for i,(j,k,v,h) in sorted(opts.items()):
        for r in sorted(h-{j,k}):
            G=p.final|signed({t:p.obs[t] for t in D|(h-{r})},p.active^{j})
            if simplify_units(sorted(G),w) is None:h.remove(r)
        print('trim',i,sorted(h))
    print('work',dict(w))
    return opts
def budget(p,options):
    reserve={1952:2205,1953:2207,1969:2211}
    for i,t in reserve.items():
        assert (1654,t) in p.final
        assert p.obs[1338]==(TRUE,1654) and 1338 in p.active
        assert any(j in p.active and -t in q for j,q in p.obs.items())
    return reserve
def fresh(p,x,V,b,choices):
    pay={}
    reserve=budget(p,choices)
    for i,(j,k,v,h) in choices.items():
        Q=set().union(*(scope(p.obs[t]) for t in h))
        if i in reserve:Q=(Q-{1654})|{reserve[i]}
        if Q&V:continue
        paths={p.chunks[t][0] for t in h}
        assert paths.isdisjoint(b)
        assert i in Q and v in Q
        pay[i]=Q,paths,p.chunks[k][0]
    edges=set()
    for a,d in combinations(pay,2):
        A,P,u=pay[a]
        D,R,v=pay[d]
        if A&D or P&R and u!=v:
            edges.add(tuple(sorted([a,d])))
    print('conflict',len(edges),sorted(edges))
    best=set()
    for j in range(100):
        order=sorted(pay,key=lambda i:(choices[i][0]==choices[i][1],i))
        if j:Random(697+j).shuffle(order)
        U=set()
        for i in order:
            if not any(i in e and U.intersection(e) for e in edges):U.add(i)
        if len(U)>len(best):best=U
    return best

if __name__=='__main__':
    p,x,V,b=params()
    opts=trim(p,dict(read()))
    U=fresh(p,x,V,b,opts)
    print('best',len(U),sorted(U))
