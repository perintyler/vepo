from bisect import insort

from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return ()

    # Store each prefix as (-utility, mask) in its final ranking order.
    best = {0: [(0, 0)]}
    for bit, edges in enumerate(graph):
        next_best = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            candidates = next_best.setdefault(dst, [])
            utility_delta = chosen * weights[bit]
            mask_delta = chosen << bit
            for cost, mask in best[src]:
                insort(candidates, (cost - utility_delta, mask | mask_delta))
                if len(candidates) > 5:
                    candidates.pop()
        best = next_best

    return tuple(mask for _, mask in best.get(0, ()))
