from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    level = {0: [1, 0, 0]}
    sev = {"P": 0, "U": 1, "F": 2}
    for edges in graph:
        nxt = {}
        for src, dst, chosen, local in edges:
            counts = level.get(src)
            if counts is None:
                continue
            out = nxt.setdefault(dst, [0, 0, 0])
            s = sev[local]
            for old, count in enumerate(counts):
                if count:
                    out[max(old, s)] += count
        level = nxt
    counts = level[0]
    start = sev[initial]
    result = [0, 0, 0]
    for old, count in enumerate(counts):
        result[max(old, start)] += count
    return tuple(result)
