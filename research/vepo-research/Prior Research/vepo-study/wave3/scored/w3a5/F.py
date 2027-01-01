from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return 0

    counts = {0: (1, 0)}
    for bit, edges in enumerate(graph):
        origin_bit = (origin >> bit) & 1
        next_counts = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in counts:
                continue
            total, below = counts[src]
            # A differing new bit dominates all earlier, less significant bits.
            if chosen < origin_bit:
                below = total
            elif chosen > origin_bit:
                below = 0
            dst_total, dst_below = next_counts.get(dst, (0, 0))
            next_counts[dst] = (dst_total + total, dst_below + below)
        counts = next_counts

    return counts.get(0, (0, 0))[1]
