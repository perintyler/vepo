from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    rank = {'P': 0, 'U': 1, 'F': 2}
    states = {(0, rank[initial]): (0, 0, 0)}
    for i, edges in enumerate(graph):
        nxt = {}
        for src, dst, chosen, local in edges:
            bit = 1 << i if chosen else 0
            for (v, s), (dist, negutil, mask) in states.items():
                if v != src:
                    continue
                key = (dst, max(s, rank[local]))
                cand = (dist + (chosen != ((origin >> i) & 1)), negutil - (weights[i] if chosen else 0), mask | bit)
                old = nxt.get(key)
                if old is None or cand < old:
                    nxt[key] = cand
        states = nxt
    vals = [((d, u, m), m) for (v, s), (d, u, m) in states.items() if v == 0 and s == 0]
    return min(vals)[1] if vals else None
