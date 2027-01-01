"""Subset finish bounds via backwards propagation of demanded files."""


def floors(parents, masks, weights, *, limit=150000, visits=500000):
    past = {-1: 0}
    for j, row in enumerate(parents):
        for i in row:
            if not -1 <= i < j or masks[i, j] < 0 or weights[i, j] < 0:
                raise ValueError("invalid arc")
            if i in past:
                past[j] = past.get(j, 0) | past[i] | masks[i, j]
    if len(parents)-1 not in past:
        raise ValueError("unreachable")
    table = {}
    score = {}
    queries = moves = 0

    def get(v, demand):
        nonlocal moves, queries
        demand &= past[v]
        if not demand:
            return 0
        key = v, demand
        if key not in table:
            queries += 1
            if queries > limit:
                raise OverflowError(("queries", queries, moves))
            val = None
            for u in parents[v]:
                if u not in past:
                    continue
                moves += 1
                if moves > visits:
                    raise OverflowError(("visits", queries, moves))
                m = masks[u, v]
                if m & demand:
                    candidate = max(get(u, demand | m), score[u, v])
                else:
                    candidate = get(u, demand)
                val = candidate if val is None else min(val, candidate)
                if val == 0:
                    break
            table[key] = val
        return table[key]

    result = {}
    height = {-1: 0}
    for j, row in enumerate(parents):
        for i in row:
            if i in past:
                e = i, j
                result[e] = get(i, masks[e])
                score[e] = result[e]+weights[e]
                h = max(height[i], score[e])
                height[j] = min(height.get(j, h), h)
    return result, height[len(parents)-1], (queries, moves)
