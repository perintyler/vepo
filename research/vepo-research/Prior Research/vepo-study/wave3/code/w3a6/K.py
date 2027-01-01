from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (None,) * (n + 1)

    # Each reachable vertex stores the best (utility, mask) at each distance.
    best = {0: [(0, 0)]}
    for bit, edges in enumerate(graph):
        origin_bit = (origin >> bit) & 1
        next_best = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            if dst not in next_best:
                next_best[dst] = [None] * (bit + 2)
            destination = next_best[dst]
            extra_distance = chosen ^ origin_bit
            extra_utility = chosen * weights[bit]
            extra_mask = chosen << bit
            for distance, prefix in enumerate(best[src]):
                if prefix is None:
                    continue
                index = distance + extra_distance
                utility = prefix[0] + extra_utility
                mask = prefix[1] | extra_mask
                incumbent = destination[index]
                if incumbent is None or utility > incumbent[0] or (
                    utility == incumbent[0] and mask < incumbent[1]
                ):
                    destination[index] = (utility, mask)
        best = next_best
        if not best:
            return (None,) * (n + 1)

    return tuple(None if entry is None else entry[1] for entry in best[0])
