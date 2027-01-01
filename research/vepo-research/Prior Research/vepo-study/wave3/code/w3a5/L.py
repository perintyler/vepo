from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0, 0)

    moments = {0: (1, 0, 0)}
    for bit, edges in enumerate(graph):
        weight = weights[bit]
        next_moments = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in moments:
                continue
            count, utility, squared = moments[src]
            if chosen:
                squared += weight * (2 * utility + weight * count)
                utility += weight * count
            dst_count, dst_utility, dst_squared = next_moments.get(dst, (0, 0, 0))
            next_moments[dst] = (
                dst_count + count,
                dst_utility + utility,
                dst_squared + squared,
            )
        moments = next_moments

    _, utility, squared = moments.get(0, (0, 0, 0))
    return (utility, squared)
