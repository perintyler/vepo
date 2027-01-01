from helper_w3a0 import transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return (None,) * n

    prefixes = [[0]]
    for bit, (rows, size) in enumerate(layers):
        following = [None] * size
        for utility, row in zip(prefixes[-1], rows):
            for choice, target in enumerate(row):
                if target >= 0:
                    candidate = utility + choice * weights[bit]
                    if following[target] is None or candidate > following[target]:
                        following[target] = candidate
        prefixes.append(following)

    suffix = [0]
    result = [None] * n
    for bit in range(n - 1, -1, -1):
        rows, _ = layers[bit]
        opposite = 1 ^ ((origin >> bit) & 1)
        previous = []
        for utility, row in zip(prefixes[bit], rows):
            best = None
            for choice, target in enumerate(row):
                if target < 0 or suffix[target] is None:
                    continue
                candidate = suffix[target] + choice * weights[bit]
                if best is None or candidate > best:
                    best = candidate
                if choice == opposite:
                    total = utility + candidate
                    if result[bit] is None or total > result[bit]:
                        result[bit] = total
            previous.append(best)
        suffix = previous
    return tuple(result)
