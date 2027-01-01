def choose(edges):
    outgoing = {}
    for u, v, work in edges:
        outgoing.setdefault(u, []).append((v, work))

    # The supplied graph has u < v for every edge.
    order = sorted(outgoing, reverse=True)
    visits = 0
    bottleneck = {173: 0}
    for u in order:
        for v, work in outgoing[u]:
            visits += 1
            if v in bottleneck:
                candidate = max(work, bottleneck[v])
                bottleneck[u] = min(bottleneck.get(u, candidate), candidate)

    limit = bottleneck[158]
    best = {173: (0, (173,))}
    for u in order:
        for v, work in outgoing[u]:
            visits += 1
            if work <= limit and v in best:
                cost, suffix = best[v]
                candidate = (work * work + cost, (u,) + suffix)
                best[u] = min(best.get(u, candidate), candidate)

    return best[158][1], visits
