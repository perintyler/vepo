from helper_w3a0 import transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return (None,) * (n + 1)

    best = [[(0, 0)]]
    for bit, (rows, size) in enumerate(layers):
        following = [[None] * (bit + 2) for _ in range(size)]
        reference = (origin >> bit) & 1
        flag = 1 << bit
        for distances, row in zip(best, rows):
            for choice, target in enumerate(row):
                if target < 0:
                    continue
                shift = choice ^ reference
                cost_delta = -choice * weights[bit]
                mask_flag = choice * flag
                target_distances = following[target]
                for distance, best_pair in enumerate(distances):
                    if best_pair is None:
                        continue
                    cost, mask = best_pair
                    candidate = (cost + cost_delta, mask | mask_flag)
                    index = distance + shift
                    current = target_distances[index]
                    if current is None or candidate < current:
                        target_distances[index] = candidate
        best = following
    return tuple(pair[1] if pair is not None else None for pair in best[0])
