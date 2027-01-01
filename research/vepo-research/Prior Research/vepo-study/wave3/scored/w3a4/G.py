from helper_w3a4 import passing_layers


def solve(n, factors, weights, origin):
    layers = passing_layers(n, factors)
    if layers is None:
        return (0,) * (n + 1)

    counts = {0: [1]}
    for i, transitions in enumerate(layers):
        next_counts = {}
        origin_bit = (origin >> i) & 1
        for state, selected, successor in transitions:
            if successor not in next_counts:
                next_counts[successor] = [0] * (i + 2)
            target = next_counts[successor]
            mismatch = selected ^ origin_bit
            for distance, count in enumerate(counts[state]):
                target[distance + mismatch] += count
        counts = next_counts

    return tuple(counts[0])
