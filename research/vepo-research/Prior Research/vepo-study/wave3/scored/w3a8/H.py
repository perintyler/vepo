from helper_w3a8 import passing_transitions


def solve(n, factors, weights, origin):
    layers = passing_transitions(n, factors)
    if layers is None:
        return ()

    best = {0: [(0, 0)]}
    for i in range(n - 1, -1, -1):
        previous = {}
        bit = 1 << i
        for state, (skip, take) in layers[i].items():
            candidates = list(best.get(skip, ()))
            candidates.extend(
                (cost - weights[i], mask | bit)
                for cost, mask in best.get(take, ())
            )
            previous[state] = sorted(candidates)[:5]
        best = previous
    return tuple(mask for _, mask in best[0])
