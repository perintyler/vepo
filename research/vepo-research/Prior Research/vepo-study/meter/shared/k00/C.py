from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    best = {0: (0, 0, 0)}
    for bit, edges in enumerate(graph):
        next_best = {}
        origin_bit = (origin >> bit) & 1
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            negative_distance, utility, negative_mask = best[src]
            candidate = (
                negative_distance - (chosen != origin_bit),
                utility + chosen * weights[bit],
                negative_mask - (chosen << bit),
            )
            if dst not in next_best or candidate > next_best[dst]:
                next_best[dst] = candidate
        best = next_best

    return -best[0][2] if 0 in best else None
