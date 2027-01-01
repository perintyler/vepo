from helper_w3a4 import passing_layers


def solve(n, factors, weights, origin):
    layers = passing_layers(n, factors)
    if layers is None:
        return (None,) * (n + 1)

    # Maximize utility first and the negative mask second.
    best = {0: [(0, 0)]}
    for i, transitions in enumerate(layers):
        next_best = {}
        origin_bit = (origin >> i) & 1
        bit_mask = 1 << i
        for state, selected, successor in transitions:
            if successor not in next_best:
                next_best[successor] = [None] * (i + 2)
            target = next_best[successor]
            mismatch = selected ^ origin_bit
            utility_change = selected * weights[i]
            mask_change = selected * bit_mask
            for distance, pair in enumerate(best[state]):
                if pair is None:
                    continue
                utility, negative_mask = pair
                candidate = (utility + utility_change, negative_mask - mask_change)
                index = distance + mismatch
                if target[index] is None or candidate > target[index]:
                    target[index] = candidate
        best = next_best

    return tuple(None if pair is None else -pair[1] for pair in best[0])
