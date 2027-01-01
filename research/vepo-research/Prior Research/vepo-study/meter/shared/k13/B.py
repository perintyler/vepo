from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    best = {0: (0, 0)}
    for bit, edges in enumerate(graph):
        next_best = {}
        weight = weights[bit]
        flag = 1 << bit
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            utility, negative_mask = best[src]
            # Maximizing the pair prefers the smaller mask on equal utility.
            candidate = (utility + chosen * weight, negative_mask - chosen * flag)
            previous = next_best.get(dst)
            if previous is None or candidate > previous:
                next_best[dst] = candidate
        best = next_best
        if not best:
            return None

    return -best[0][1]
