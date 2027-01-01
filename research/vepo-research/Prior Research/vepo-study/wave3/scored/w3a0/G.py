from helper_w3a0 import transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return (0,) * (n + 1)
    counts = [[1]]
    for bit, (rows, size) in enumerate(layers):
        following = [[0] * (bit + 2) for _ in range(size)]
        reference = (origin >> bit) & 1
        for distances, row in zip(counts, rows):
            for choice, target in enumerate(row):
                if target < 0:
                    continue
                shift = choice ^ reference
                for distance, count in enumerate(distances):
                    following[target][distance + shift] += count
        counts = following
    return tuple(counts[0])
