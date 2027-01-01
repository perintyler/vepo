from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    best = {0: (0, 0)}  # vertex -> (utility, mask)
    for i, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            utility, mask = best[src]
            candidate = (utility + (weights[i] if chosen else 0), mask | ((1 << i) if chosen else 0))
            old = following.get(dst)
            if old is None or candidate[0] > old[0] or (candidate[0] == old[0] and candidate[1] < old[1]):
                following[dst] = candidate
        best = following
    return best.get(0, (None,))[1]
