from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    rank = {'P': 0, 'U': 1, 'F': 2}
    states = {(0, rank[initial]): [0] * n}
    states[(0, rank[initial])][0:0] = []
    for i, edges in enumerate(graph):
        nxt = {}
        for src, dst, chosen, local in edges:
            for (v, s), vec in states.items():
                if v != src:
                    continue
                key = (dst, max(s, rank[local]))
                row = nxt.setdefault(key, [0] * n)
                for j, x in enumerate(vec):
                    row[j] += x
                if chosen:
                    row[i] += sum(vec) + 1
        states = nxt
    return tuple(states.get((0, 0), [0] * n))
