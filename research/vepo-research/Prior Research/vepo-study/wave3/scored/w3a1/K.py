from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (None,) * (n + 1)

    # Negated utilities make the desired utility and mask order lexicographic.
    best = {0: [(0, 0)]}
    for bit, edges in enumerate(graph):
        next_best = {}
        origin_bit = (origin >> bit) & 1
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            if dst not in next_best:
                next_best[dst] = [None] * (bit + 2)
            target = next_best[dst]
            distance_change = chosen ^ origin_bit
            cost = -weights[bit] * chosen
            mask_bit = chosen << bit
            for distance, entry in enumerate(best[src]):
                if entry is None:
                    continue
                new_distance = distance + distance_change
                candidate = (entry[0] + cost, entry[1] | mask_bit)
                previous = target[new_distance]
                if previous is None or candidate < previous:
                    target[new_distance] = candidate
        best = next_best

    if 0 not in best:
        return (None,) * (n + 1)
    return tuple(None if entry is None else entry[1] for entry in best[0])
