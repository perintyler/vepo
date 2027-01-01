from helper_w3a0 import prefix_counts, suffix_counts, transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return ((0,) * n,) * n

    prefixes = prefix_counts(layers)
    suffixes = suffix_counts(layers)
    result = [[0] * n for _ in range(n)]
    for first in range(n):
        counts = prefixes[first]
        for second in range(first, n):
            rows, size = layers[second]
            following = [0] * size
            suffix = suffixes[second + 1]
            joint = 0
            for count, (zero, one) in zip(counts, rows):
                if one >= 0:
                    following[one] += count
                    joint += count * suffix[one]
                if zero >= 0 and second != first:
                    following[zero] += count
            result[first][second] = joint
            result[second][first] = joint
            counts = following
    return tuple(tuple(row) for row in result)
