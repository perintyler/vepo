def reduce(n,rules,work):
    adj={i:set() for i in range(1,n+1)}
    for c in rules:
        if len(c)==2 and min(c)<0<max(c): adj[-min(c)].add(max(c))
    reach={}
    for v in adj:
        s={v}
        q=[v]
        while q:
            u=q.pop()
            work['visits']+=len(adj[u])
            assert work['visits']<=7000000
            for w in adj[u]:
                if w not in s:
                    s.add(w)
                    q.append(w)
        reach[v]=s
    rep={v:min(w for w in reach[v] if v in reach[w]) for v in adj}
    members=defaultdict(int)
    for v,r in rep.items(): members[idx(r)]|=idx(v)
    dag={r:{rep[v] for v in reach[r]}-{r} for r in set(rep.values())}
    reduced=set()
    for v,s in dag.items():
        cover=s-set().union(*(dag[w] for w in s))
        reduced.update((-v,w) for w in cover)
    for c in rules:
        if len(c)==2 and min(c)<0<max(c): continue
        if any(v in reach[-u] for u in c if u<0 for v in c if v>0): continue
        reduced.add(tuple(sorted({rep[abs(v)]*(1 if v>0 else -1) for v in c})))
    work.update(dict(reps=len(members),rules=len(reduced)))
    return rep,dag,dict(members),sorted(reduced)

