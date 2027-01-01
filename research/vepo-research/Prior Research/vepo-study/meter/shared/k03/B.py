from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    rank = {'P': 0, 'U': 1, 'F': 2}
    states = {(0, rank[initial]): (0, 0)}
    for i, edges in enumerate(graph):
        nxt = {}
        for src, dst, chosen, local in edges:
            bit = 1 << i if chosen else 0
            add = weights[i] if chosen else 0
            for (v, s), (value, mask) in states.items():
                if v != src:
                    continue
                key = (dst, max(s, rank[local]))
                cand = (value + add, mask | bit)
                old = nxt.get(key)
                if old is None or cand[0] > old[0] or (cand[0] == old[0] and cand[1] < old[1]):
                    nxt[key] = cand
        states = nxt
    return min(((-value, mask) for (v, s), (value, mask) in states.items() if v == 0 and s == 0), default=None) and None if False else _best(states)


def _best(states):
    vals = [(value, mask) for (v, s), (value, mask) in states.items() if v == 0 and s == 0]
    return min(vals, key=lambda z: (-z[0], z[1]))[1] if vals else None
