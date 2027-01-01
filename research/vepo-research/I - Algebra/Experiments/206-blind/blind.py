"""Blind composition of sender labels when inputs have a common completion."""
from progress import _bits


def square(edges):
    crossed = []
    for i, g in enumerate(edges):
        two = g
        for j in _bits(g):
            two |= edges[j]
        crossed.append(two & ~(1 << i))
    return tuple(crossed)


def table(warm, colors):
    """Check a proposed coloring of union keys and synthesize its partial operation."""
    if len(colors) != len(warm.keys):
        raise ValueError("one color per key")
    index = dict(zip(warm.keys, colors))
    result = {}
    for i, s in enumerate(warm.edges):
        a = colors[i]
        result[a, a] = a
        for j in _bits(s):
            b = colors[j]
            if a == b:
                raise ValueError("ambiguous at the receiver")
            c = index[warm.ports.union(warm.keys[i], warm.keys[j])]
            if result.setdefault((a, b), c) != c:
                raise ValueError("ambiguous at merge")
    return result


def cyclic(x, y):
    """Coordinatewise larger levels modulo three. Each difference must be at most one."""
    if len(x) != len(y):
        raise ValueError("different dimensions")
    return tuple(b if (b-a) % 3 == 1 else a for a, b in zip(x, y))


def contract(warm, budget=250000):
    """A feasible coloring by safe identifications. No minimality guarantee."""
    n = len(warm.keys)
    rows = [dict() for _ in range(n)]
    index = {x: i for i, x in enumerate(warm.keys)}
    for i, g in enumerate(warm.edges):
        for j in _bits(g):
            rows[i][j] = index[warm.ports.union(warm.keys[i], warm.keys[j])]
    conflicts = list(square(warm.edges))
    groups = {i: 1 << i for i in range(n)}
    colors = list(range(n))
    calls = 0
    for i in sorted(groups, key=lambda j: -conflicts[j].bit_count()):
        if i not in groups:
            continue
        for j in list(groups):
            if j == i or conflicts[i] & groups[j]:
                continue
            calls += 1
            if calls > budget:
                raise OverflowError("contraction budget")
            if any(x != y and not (x in (i, j) and y in (i, j))
                   for k, x in rows[j].items() if (y := rows[i].get(k)) is not None):
                continue
            for v in _bits(groups[j]):
                colors[v] = i
            groups[i] |= groups.pop(j)
            conflicts[i] |= conflicts[j]
            rows[i].update(rows[j])
            rows[j].clear()
            for k in groups:
                if j in rows[k]:
                    rows[k][i] = rows[k].pop(j)
                for a, c in rows[k].items():
                    if c == j:
                        rows[k][a] = i
    dense = {v: i for i, v in enumerate(groups)}
    result = tuple(dense[c] for c in colors)
    table(warm, result)
    return result, calls
