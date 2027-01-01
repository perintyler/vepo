"""Deterministic messages for a receiver privately pricing route alternatives."""
from functools import lru_cache

from progress import _bits
from synclabel import color,seek


def ranges(window, toll):
    """Spread over all path pairs and over one split/rejoin, respectively."""
    outgoing = {}
    lo,hi = {window.start:0},{window.start:0}
    for u,v in sorted(window.edges):
        outgoing.setdefault(u,[]).append(v)
        x = toll[u,v]
        lo[v] = min(lo.get(v,lo[u]+x),lo[u]+x)
        hi[v] = max(hi.get(v,hi[u]+x),hi[u]+x)

    @lru_cache(None)
    def gap(x,y):
        if x==y:
            return 0
        if x<y:
            return max(toll[x,z]+gap(z,y) for z in outgoing[x])
        return max(gap(x,z)-toll[y,z] for z in outgoing[y])

    best = 0
    for u,row in outgoing.items():
        for x in row:
            for y in row:
                if x!=y:
                    best = max(best,toll[u,x]-toll[u,y]+gap(x,y))
    return hi[window.stop]-lo[window.stop],best


def conflicts(senders, receiver, masks):
    graphs = [[0]*len(senders) for _ in range(3)]
    for i,a in enumerate(senders):
        for j in range(i):
            b = senders[j]
            toll = {e:sum(a.get(k,0)-b.get(k,0) for k in _bits(masks[e]))
                    for e in receiver.edges}
            global_gap, local_gap = ranges(receiver,toll)
            for adj,conflict in zip(graphs,(global_gap>0,global_gap>=2,local_gap>=2)):
                if conflict:
                    adj[i] |= 1<<j
                    adj[j] |= 1<<i
    return graphs


def protocol(adj, *, limit=100000):
    """Produce a class per sender. The clique is a verifiable lower bound."""
    clique,labels = color(adj)
    if len(clique)<len(set(labels)):
        matching,_ = seek(adj,labels,limit=limit)
        if matching is not None:
            clique = matching
    return labels,clique


def respond(window, masks, candidates, private):
    """Common best response to a compatible class with integer edge tolls."""
    if not candidates or any(type(private[e]) is not int for e in window.edges):
        raise ValueError("integer tolls and nonempty class required")
    best = {window.start:(0,(window.start,))}
    for e in sorted(window.edges):
        a,b = e
        cost,path = best[a]
        cost += len(candidates)*private[e]
        cost += sum(x.get(i,0) for i in _bits(masks[e]) for x in candidates)
        choice = cost,path+(b,)
        best[b] = min(best.get(b,choice),choice)
    return best[window.stop][1]
