from itertools import combinations

def cover(group,paths):
    for k in range(len(paths)+1):
        for cols in combinations(paths,k):
            if sum(s.isdisjoint(cols) for s in group)<=k:
                return list(cols)
    raise ValueError('invalid incidence')

def tour(group,paths,visit,choose=cover):
    cols=choose(group,paths)
    if not cols:return
    last=cols[-1]
    outside=[i for i,s in enumerate(group) if s.isdisjoint(cols)]
    unknown=set(range(len(group)))
    active=set()
    seen=set()
    def ask(p,ids):
        if not ids:return
        live=set(visit(p,ids))
        active.update(live)
        unknown.difference_update(ids)
        seen.update((p,i if p in group[i] else None) for i in live)
    for p in cols:
        ids=[i for i in sorted(unknown) if p in group[i]]
        if p==last:
            ids.extend(i for i in sorted(active) if p in group[i])
            donor=next((i for i in sorted(active) if p not in group[i]),None)
            if donor is not None:
                ask(p,ids+[donor])
                break
        if outside:ids.append(outside.pop())
        ask(p,ids)
    assert len(unknown)<=1
    order=[p for p in paths if p!=last]
    if unknown:
        i,=unknown
        order.sort(key=lambda p:p not in group[i])
    for p in order:
        ids=[i for i in sorted(active|unknown) if p in group[i] and (p,i) not in seen]
        if (p,None) not in seen:
            donor=next((i for i in sorted(active) if p not in group[i]),None)
            if donor is not None:ids.append(donor)
        ask(p,ids)
    assert not unknown

