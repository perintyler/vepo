from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    rank = {'P': 0, 'U': 1, 'F': 2}
    states = {0: [0, 0, 0]}
    states[0][rank[initial]] = 1
    for edges in graph:
        nxt = {}
        for src, dst, chosen, local in edges:
            row = nxt.setdefault(dst, [0, 0, 0])
            for s, count in enumerate(states.get(src, (0, 0, 0))):
                row[max(s, rank[local])] += count
        states = nxt
    return tuple(states.get(0, (0, 0, 0)))
