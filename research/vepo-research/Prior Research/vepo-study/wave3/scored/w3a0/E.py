from helper_w3a0 import prefix_counts, transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return None
    prefixes = prefix_counts(layers)
    if origin >= prefixes[-1][0]:
        return None

    suffix = [1]
    mask = 0
    rank = origin
    for bit in range(n - 1, -1, -1):
        rows, _ = layers[bit]
        zero_count = sum(
            count * suffix[zero]
            for count, (zero, _) in zip(prefixes[bit], rows)
            if zero >= 0
        )
        choice = int(rank >= zero_count)
        if choice:
            rank -= zero_count
            mask |= 1 << bit
        suffix = [suffix[row[choice]] if row[choice] >= 0 else 0 for row in rows]
    return mask
