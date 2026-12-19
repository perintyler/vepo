"""Compile declared local contribution predicates to a layered decision graph.

Keep every edge, including both choices that might lead to the same child.
Only labels in the same layer of one compiled graph are comparable.
"""
_SEVERITY = {"P": 0, "U": 1, "F": 2}


def _edge_verdict(mask, group):
    level = 0
    for scope, table in group:
        index = sum(((mask >> bit) & 1) << j for j, bit in enumerate(scope))
        level = max(level, _SEVERITY[table[index]])
        if level == 2:
            break
    return "PUF"[level]


def layers(n, factors):
    """Return (constant verdict, immutable edge layers) for valid binary factors.

    Edge tuples hold (source, target, chosen, local verdict). Both endpoint
    IDs are bit masks restricted to the corresponding cut. The first and
    final cuts have only vertex 0. No edge includes a prior verdict.
    """
    constants = []
    closing = [[] for _ in range(n)]
    last = list(range(n))
    for scope, table in factors:
        if not scope:
            constants.append((scope, table))
            continue
        end = max(scope)
        closing[end].append((scope, table))
        for bit in scope:
            last[bit] = max(last[bit], end)

    expires = [0] * n
    for bit, end in enumerate(last):
        expires[end] |= 1 << bit

    states = {0}
    graph = []
    keep = 0
    for bit, group in enumerate(closing):
        select = 1 << bit
        keep = (keep | select) & ~expires[bit]
        edges = []
        next_states = set()
        for src in sorted(states):
            for chosen in (0, 1):
                mask = src | (chosen << bit)
                dst = mask & keep
                edges.append((src, dst, chosen, _edge_verdict(mask, group)))
                next_states.add(dst)
        states = next_states
        graph.append(tuple(edges))
    return _edge_verdict(0, constants), tuple(graph)
