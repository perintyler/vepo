from helper_w3a0 import transitions


def solve(n, factors, weights, origin):
    layers = transitions(n, factors)
    if layers is None:
        return (0, 0)

    moments = [(1, 0, 0)]
    for bit, (rows, size) in enumerate(layers):
        following = [[0, 0, 0] for _ in range(size)]
        for (count, total, squares), row in zip(moments, rows):
            for choice, target in enumerate(row):
                if target < 0:
                    continue
                increment = choice * weights[bit]
                entry = following[target]
                entry[0] += count
                entry[1] += total + count * increment
                entry[2] += squares + 2 * increment * total + count * increment ** 2
        moments = following
    return tuple(moments[0][1:])
