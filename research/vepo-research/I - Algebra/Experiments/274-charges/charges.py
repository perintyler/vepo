"""Safe pruning for quadratic shortest paths with repeated-file costs."""
from collections import Counter
from crosscost import dot,score,touches
from progress import _bits


def residuals(labels):
    """Nonnegative reduced counts and the unavoidable count vector."""
    start,stop = min(labels)[0],max(labels)[1]
    prefix = {start:Counter()}
    for (u,v),z in sorted(labels.items()):
        x = prefix[u]+z
        prefix[v] = x if v not in prefix else prefix[v]&x
    return prefix[stop],{(u,v):prefix[u]+z-prefix[v] for (u,v),z in labels.items()}


def charge(labels,base,reverse=False,*,stats=None):
    """Condition on each edge, lower-bound collisions with its predecessors."""
    def flip(e):
        return (-e[1],-e[0]) if reverse else e
    edges = sorted(map(flip,labels))
    source,end = edges[0][0],edges[-1][1]
    prices = {}
    front = {source:0}
    parent = {}
    for a,b in edges:
        z = labels[flip((a,b))]
        cost = dot(z,base)+score(z)
        if z:
            dist = {source:0}
            for u,v in edges:
                if u>=a:
                    break
                if v<=a:
                    if stats is not None:
                        stats['inner'] = stats.get('inner',0)+1
                    alt = dist[u]+dot(labels[flip((u,v))],z)
                    dist[v] = min(alt,dist.get(v,alt))
            cost += dist[a]
        prices[a,b] = cost
        value = front[a]+cost
        if b not in front or value<front[b]:
            front[b] = value
            parent[b] = a
    tail = {end:score(base)}
    forced = {}
    for a,b in reversed(edges):
        value = prices[a,b]+tail[b]
        forced[flip((a,b))] = front[a]+value
        tail[a] = min(value,tail.get(a,value))
    path = [end]
    while path[-1]!=source:
        path.append(parent[path[-1]])
    result = tuple(-v for v in path) if reverse else tuple(reversed(path))
    return tail[source],forced,result


def prune(masks,*,rounds=12,incumbent=None,stats=None):
    """Input must be trimmed to complete routes, with increasing vertex IDs."""
    if any(type(m) is not int or m<0 for m in masks.values()):
        raise ValueError("nonnegative integer masks required")
    labels = {e:Counter(_bits(m)) for e,m in masks.items()}
    if not labels or any(u>=v for u,v in labels):
        raise ValueError("nonempty ordered path graph required")
    start,stop = min(labels)[0],max(labels)[1]
    if incumbent is not None:
        if (not incumbent or incumbent[0]!=start or incumbent[-1]!=stop or
                any(e not in labels for e in zip(incumbent,incumbent[1:]))):
            raise ValueError("invalid incumbent")
    best = None if incumbent is None else (score(touches(incumbent,masks)),tuple(incumbent))
    trace = []
    if rounds<1:
        raise ValueError("positive round limit required")
    for _ in range(rounds):
        base,reduced = residuals(labels)
        bounds = [charge(data,b,r,stats=stats) for b,data in
                  ((Counter(),labels),(base,reduced)) for r in (False,True)]
        for _,_,path in bounds:
            trial = score(touches(path,masks)),path
            best = min(best,trial) if best else trial
        keep = sorted(e for e in labels if max(q[e] for _,q,_ in bounds)<=best[0])
        forward = {start:1}
        for u,v in keep:
            forward[v] = forward.get(v,0)+forward.get(u,0)
        backward = {stop}
        for u,v in reversed(keep):
            if v in backward:
                backward.add(u)
        new = {(u,v):labels[u,v] for u,v in keep if forward.get(u) and v in backward}
        trace.append((len(labels),tuple(z for z,_,_ in bounds),best[0],len(new),forward[stop]))
        if len(new)==len(labels):
            break
        labels = new
    return set(labels),best,trace
