def _prune(points):
    best = {}
    for c, v, m in points:
        old = best.get(c)
        if old is None or v > old[0] or (v == old[0] and m < old[1]):
            best[c] = (v, m)
    out, high = [], None
    for c in sorted(best):
        v, m = best[c]
        if high is None or v > high:
            out.append((c, v, m))
            high = v
    return out

def frontier(graph, budget):
    constant, layers = graph
    if constant != 'P':
        return ()
    cur = {0: [(0, 0, 0)]}
    for i, edges in enumerate(layers):
        by_src = {}
        for e in edges:
            by_src.setdefault(e[0], []).append(e)
        nxt = {}
        for src, points in cur.items():
            for _, dst, choice, verdict, dc, dv in by_src.get(src, ()):
                if verdict != 'P':
                    continue
                dest = nxt.setdefault(dst, [])
                for c, v, m in points:
                    nc = c + dc
                    if nc <= budget:
                        dest.append((nc, v + dv, m | (choice << i)))
        cur = {d: _prune(p) for d, p in nxt.items()}
    return tuple(_prune(cur.get(0, ())))
