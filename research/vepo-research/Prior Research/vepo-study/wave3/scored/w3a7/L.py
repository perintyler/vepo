from helper_w3a7 import extend, prepare


def solve(n, factors, weights, origin):
    layers = prepare(n, factors)
    if layers is None:
        return 0, 0

    moments = {0: (1, 0, 0)}
    for weight, layer in zip(weights, layers):
        next_moments = {}
        for state, (count, total, squared) in moments.items():
            for chosen, new_state in extend(state, layer):
                shift = weight if chosen else 0
                old_count, old_total, old_squared = next_moments.get(
                    new_state, (0, 0, 0)
                )
                next_moments[new_state] = (
                    old_count + count,
                    old_total + total + count * shift,
                    old_squared + squared + 2 * shift * total + count * shift**2,
                )
        moments = next_moments
    _, total, squared = moments.get(0, (0, 0, 0))
    return total, squared
