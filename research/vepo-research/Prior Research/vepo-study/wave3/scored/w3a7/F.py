from helper_w3a7 import extend, prepare


def solve(n, factors, weights, origin):
    layers = prepare(n, factors)
    if layers is None:
        return 0

    # A new high bit decides the comparison whenever it differs from origin.
    counts = {0: (1, 0)}
    for bit, layer in enumerate(layers):
        origin_bit = (origin >> bit) & 1
        next_counts = {}
        for state, (total, below) in counts.items():
            for chosen, new_state in extend(state, layer):
                if chosen < origin_bit:
                    new_below = total
                elif chosen == origin_bit:
                    new_below = below
                else:
                    new_below = 0
                old_total, old_below = next_counts.get(new_state, (0, 0))
                next_counts[new_state] = old_total + total, old_below + new_below
        counts = next_counts
    return counts.get(0, (0, 0))[1]
