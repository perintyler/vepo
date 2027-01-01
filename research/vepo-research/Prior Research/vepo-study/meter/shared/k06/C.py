from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    rank = {'P': 0, 'U': 1, 'F': 2}
    # At each cut and severity, retain the best prefix under the final
    # lexicographic objective: distance, negative utility, integer mask.
    states = {0: {rank[initial]: (0, 0, 0)}}
    for i, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            by_severity = states.get(src)
            if by_severity is None:
                continue
            target = following.setdefault(dst, {})
            bit = 1 << i
            delta_d = int(chosen != ((origin >> i) & 1))
            delta_u = weights[i] if chosen else 0
            for severity, (distance, utility, mask) in by_severity.items():
                new_severity = max(severity, rank[local])
                candidate = (distance + delta_d, utility + delta_u,
                             mask | (bit if chosen else 0))
                old = target.get(new_severity)
                if old is None or (candidate[0], -candidate[1], candidate[2]) < (old[0], -old[1], old[2]):
                    target[new_severity] = candidate
        states = following
    best = None
    for by_severity in states.values():
        candidate = by_severity.get(0)
        if candidate is not None and (best is None or (candidate[0], -candidate[1], candidate[2]) < (best[0], -best[1], best[2])):
            best = candidate
    return None if best is None else best[2]
