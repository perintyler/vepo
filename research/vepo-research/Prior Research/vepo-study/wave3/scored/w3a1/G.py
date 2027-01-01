from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0,) * (n + 1)

    counts = {0: [1]}
    for bit, edges in enumerate(graph):
        following = {}
        origin_bit = (origin >> bit) & 1
        for src, dst, chosen, local in edges:
            if local != "P" or src not in counts:
                continue
            if dst not in following:
                following[dst] = [0] * (bit + 2)
            target = following[dst]
            distance_change = chosen ^ origin_bit
            for distance, count in enumerate(counts[src]):
                target[distance + distance_change] += count
        counts = following

    return tuple(counts[0]) if 0 in counts else (0,) * (n + 1)
