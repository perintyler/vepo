def _combine(counts):
    return 'F' if counts[0] else ('U' if counts[1] else 'P')

def explain(n, signals, rules, mask):
    rank = {'F': 0, 'U': 1, 'P': 2}
    counts, rv = [0, 0, 0], []
    for scope, table in rules:
        ix = sum(((mask >> b) & 1) << j for j, b in enumerate(scope))
        v = table[ix]
        rv.append(v)
        counts[rank[v]] += 1
    cost = value = 0
    impacts = [[] for _ in range(n)]
    for scope, c, v in signals:
        if scope and any(mask >> b & 1 for b in scope):
            cost += c
            value += v
            for b in scope:
                if mask >> b & 1:
                    impacts[b].append((c, v))
    rule_impacts = [[] for _ in range(n)]
    for k, (scope, table) in enumerate(rules):
        for b in scope:
            if mask >> b & 1:
                ix = sum((((mask >> x) & 1) if x != b else 0) << j for j, x in enumerate(scope))
                nv = table[ix]
                if nv != rv[k]:
                    rule_impacts[b].append((rv[k], nv))
    lost = [None] * n
    for b in range(n):
        if mask >> b & 1:
            cc = counts[:]
            for old, new in rule_impacts[b]:
                cc[rank[old]] -= 1
                cc[rank[new]] += 1
            lost[b] = (_combine(cc), sum(c for c, _ in impacts[b]),
                       sum(v for _, v in impacts[b]))
    return _combine(counts), cost, value, tuple(lost)
