from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return ()

    # A common suffix adds the same utility and higher mask bits to each prefix.
    best = {0: [(0, 0)]}
    for bit, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            cost = -weights[bit] * chosen
            mask_bit = chosen << bit
            following.setdefault(dst, []).extend(
                (prefix_cost + cost, prefix_mask | mask_bit)
                for prefix_cost, prefix_mask in best[src]
            )
        best = {dst: sorted(candidates)[:5] for dst, candidates in following.items()}

    return tuple(mask for cost, mask in best.get(0, ()))
