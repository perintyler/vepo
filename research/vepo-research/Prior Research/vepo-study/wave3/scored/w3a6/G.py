from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0,) * (n + 1)

    # Each reachable vertex stores counts indexed by distance in the prefix.
    counts = {0: [1]}
    for bit, edges in enumerate(graph):
        origin_bit = (origin >> bit) & 1
        next_counts = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in counts:
                continue
            if dst not in next_counts:
                next_counts[dst] = [0] * (bit + 2)
            destination = next_counts[dst]
            extra_distance = chosen ^ origin_bit
            for distance, count in enumerate(counts[src]):
                destination[distance + extra_distance] += count
        counts = next_counts
        if not counts:
            return (0,) * (n + 1)

    return tuple(counts[0])
