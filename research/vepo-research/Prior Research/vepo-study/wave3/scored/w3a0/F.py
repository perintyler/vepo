from helper_w3a0 import prefix_counts, transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return 0
    prefixes = prefix_counts(layers)
    suffix = [1]
    result = 0
    for bit in range(n - 1, -1, -1):
        rows, _ = layers[bit]
        choice = (origin >> bit) & 1
        if choice:
            result += sum(
                count * suffix[zero]
                for count, (zero, _) in zip(prefixes[bit], rows)
                if zero >= 0
            )
        suffix = [suffix[row[choice]] if row[choice] >= 0 else 0 for row in rows]
    return result
