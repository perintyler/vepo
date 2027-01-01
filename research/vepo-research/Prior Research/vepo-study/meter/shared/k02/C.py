from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    # All prefixes at a vertex have the same available suffixes.
    # Each suffix adds the same values to these three ranking fields.
    best = {0: (0, 0, 0)}
    for bit, edges in enumerate(graph):
        next_best = {}
        origin_bit = (origin >> bit) & 1
        bit_mask = 1 << bit
        weight = weights[bit]
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            distance, negative_utility, mask = best[src]
            candidate = (
                distance + (chosen ^ origin_bit),
                negative_utility - chosen * weight,
                mask + chosen * bit_mask,
            )
            previous = next_best.get(dst)
            if previous is None or candidate < previous:
                next_best[dst] = candidate
        best = next_best

    result = best.get(0)
    return None if result is None else result[2]
