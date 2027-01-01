from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    best = {0: (0, 0)}
    for bit, edges in enumerate(graph):
        next_best = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            negative_utility, mask = best[src]
            candidate = (
                negative_utility - chosen * weights[bit],
                mask | (chosen << bit),
            )
            previous = next_best.get(dst)
            if previous is None or candidate < previous:
                next_best[dst] = candidate
        best = next_best

    result = best.get(0)
    return None if result is None else result[1]
