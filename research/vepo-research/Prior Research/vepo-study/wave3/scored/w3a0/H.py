from helper_w3a0 import transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return ()
    best = [[(0, 0)]]
    for bit, (rows, size) in enumerate(layers):
        following = [[] for _ in range(size)]
        flag = 1 << bit
        for candidates, (zero, one) in zip(best, rows):
            if zero >= 0:
                following[zero].extend(candidates)
            if one >= 0:
                following[one].extend(
                    (cost - weights[bit], mask | flag) for cost, mask in candidates
                )
        best = [sorted(candidates)[:5] for candidates in following]
    return tuple(mask for _, mask in best[0])
