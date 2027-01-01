"""Exact budgeted coverage for valid, explicitly supplied factors."""
from compiler import compile_graph
from ordering import order, remap
from pareto import frontier


def combine(signals):
    """OR is symmetric, so signals on the same set always fire together."""
    totals = {}
    for scope, charge, reward in signals:
        if scope:
            key = tuple(sorted(scope))
            cost, value = totals.get(key, (0, 0))
            totals[key] = cost + charge, value + reward
    return [(key, cost, value) for key, (cost, value) in totals.items()
            if cost or value]


def _width(permutation, signals, rules):
    assigned = set()
    width = 0
    for bit in permutation:
        assigned.add(bit)
        live = set()
        for scope, _ in rules:
            if not assigned.issuperset(scope):
                live.update(assigned.intersection(scope))
        flags = sum(not assigned.isdisjoint(scope) and not assigned.issuperset(scope)
                    for scope, _, _ in signals)
        width = max(width, len(live) + flags)
    return width


def layout(n, signals, rules):
    """Finish each connected component before starting another."""
    neighbors = [[] for _ in range(n)]
    for scope, *_ in (*signals, *rules):
        for bit in scope[1:]:
            neighbors[scope[0]].append(bit)
            neighbors[bit].append(scope[0])

    component = {}
    parts = {}
    for start in range(n):
        if start in component:
            continue
        pending = [start]
        component[start] = start
        bits = []
        while pending:
            bit = pending.pop()
            bits.append(bit)
            for other in neighbors[bit]:
                if other not in component:
                    pending.append(other)
                    component[other] = start
        parts[start] = sorted(bits), [], []
    for index, rows in enumerate((signals, rules), 1):
        for row in rows:
            if row[0]:
                parts[component[row[0][0]]][index].append(row)

    result = []
    for bits, charges, tests in parts.values():
        if 1 < len(bits) <= 60 and len(charges) + len(tests) <= 100:
            local = remap(bits, charges, tests)
            greedy = tuple(bits[i] for i in order(len(bits), *local))
            if _width(greedy, charges, tests) < _width(bits, charges, tests):
                bits = greedy
        result.extend(bits)
    return tuple(result)


def plan(n, signals, rules, budget, permutation=None):
    """Return increasing (cost, value, original mask) Pareto points."""
    if any(not scope and table != 'P' for scope, table in rules):
        return ()
    signals = combine(signals)
    if permutation is None:
        permutation = layout(n, signals, rules)
    elif sorted(permutation) != list(range(n)):
        raise ValueError("Expected each choice exactly once")
    graph = compile_graph(n, *remap(permutation, signals, rules))
    # Compare ties in original coordinates even at intermediate merges.
    return frontier(graph, budget, permutation=permutation)
