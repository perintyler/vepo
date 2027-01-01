def tour(group,paths,visit):
    # visit(path,indices) returns the active subset of those indices.
    buckets={p:[] for p in paths}
    for i,p in enumerate(group):buckets[p].append(i)
    rank=sorted(paths,key=lambda p:-len(buckets[p]))
    rest=len(group)
    for q,p in enumerate(rank,1):
        rest-=len(buckets[p])
        if rest<=q:break
    extras=[i for p in rank[q:] for i in buckets[p]]
    active=set()
    dead=set()
    covered=set()
    private=set()
    def test(p,indices):
        if not indices:return
        live=set(visit(p,indices))
        active.update(live)
        dead.update(set(indices)-live)
        for i in live:
            if group[i]==p:private.add(i)
            else:covered.add(p)
    for t,p in enumerate(rank[:q]):
        test(p,buckets[p]+extras[t:t+1])
        if active:break
    if not active:
        assert len(dead)==len(group)
        return
    witness=min(active)
    last=group[witness]
    for p in [z for z in paths if z!=last]+[last]:
        ids=[i for i in buckets[p] if i not in private and i not in dead]
        if p not in covered:
            backup=next((i for i in active if group[i]!=p),None)
            if backup is not None:ids.append(backup)
        test(p,ids)
    assert active==private and len(active)+len(dead)==len(group)

