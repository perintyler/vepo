from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0, 0)

    moments = {0: (1, 0, 0)}
    for bit, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in moments:
                continue
            count, total, squares = moments[src]
            previous_count, previous_total, previous_squares = following.get(
                dst, (0, 0, 0)
            )
            shift = chosen * weights[bit]
            following[dst] = (
                previous_count + count,
                previous_total + total + shift * count,
                previous_squares + squares + 2 * shift * total + shift * shift * count,
            )
        moments = following

    return moments.get(0, (0, 0, 0))[1:]
