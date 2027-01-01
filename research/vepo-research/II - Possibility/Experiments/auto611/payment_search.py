"""Solve guarded hitting problems by splitting prices that connect many rows."""

from collections import Counter, defaultdict
from itertools import combinations

from caller_diagrams import inverter
from conditional_prices import components, local, simplify
from migration_check import require


def negative(dag, terms, work):
    """Region where a signed sum of Boolean functions is strictly negative."""
    terms_by_size = sorted(((u, a) for u, a in terms.items() if u >= 2 and a),
                           key=lambda pair: (-abs(pair[1]), pair[0]))
    inv = inverter(dag)

    def visit(context, offset, remaining):
        work.charge("compare", 1, 200000)
        work.charge("terms", len(remaining))
        free = []
        for u, a in remaining:
            if not dag.apply(context, u):
                continue
            if not dag.apply(context, inv(u)):
                offset += a
            else:
                free.append((u, a))
        if offset + sum(max(a, 0) for _, a in free) < 0:
            return context
        if offset + sum(min(a, 0) for _, a in free) >= 0:
            return 0
        u, a = free[0]
        left = visit(dag.apply(context, inv(u)), offset, free[1:])
        right = visit(dag.apply(context, u), offset+a, free[1:])
        return dag.apply(left, right, True)

    result = visit(1, terms.get(1, 0), terms_by_size)
    inv.cache_clear()
    return result


def prune(dag, rows, work):
    """On regions covered by a stricter clause the larger one is redundant."""
    inv = inverter(dag)
    kept = {}
    for row in sorted(rows, key=lambda r: (len(r), r)):
        u = rows[row]
        if len(row) < 10:
            subsets = (s for i in range(1, len(row)) for s in combinations(row, i))
        else:
            work.charge("subset_scan", len(kept)*len(row))
            subsets = (s for s in kept if set(s) < set(row))
        for s in subsets:
            work.charge("prune", 1)
            if s in kept:
                u = dag.apply(u, inv(kept[s]))
        if u:
            kept[row] = u
    inv.cache_clear()
    return kept


def split_price(dag, rows, scope, items, weights, work):
    work.charge("pivots", 1, 200)
    count = Counter(i for row in items for i in row)
    pivot = min(scope, key=lambda j: (-count[j], j))
    yes = {row: rows[row] for row in items if pivot not in row}
    no = defaultdict(int)
    for row in items:
        rest = tuple(i for i in row if i != pivot)
        require(rest)  # No unit clauses remain after simplification.
        no[rest] = dag.apply(no[rest], rows[row], True)
    paid = optimize(dag, yes, {}, weights, work)
    paid[pivot] = 1
    unpaid = optimize(dag, no, {}, weights, work)

    difference = Counter()
    for i in scope:
        difference[paid.get(i, 0)] += weights[i]
        difference[unpaid.get(i, 0)] -= weights[i]
    less = negative(dag, difference, work)
    inv = inverter(dag)
    other = inv(less)
    inv.cache_clear()
    return {i: dag.apply(dag.apply(less, paid.get(i, 0)),
                         dag.apply(other, unpaid.get(i, 0)), True) for i in scope}


def optimize(dag, guards, forced, weights, work):
    """Return minimum-cost payment predicates for positive integer prices."""
    rows, result = simplify(dag, prune(dag, guards, work), forced, weights, work)
    for scope, items in components(rows):
        if len(scope) < 32 or len({rows[r] for r in items}) < 8:
            solution = local(dag, rows, (scope, items), weights, work)
        else:
            solution = split_price(dag, rows, scope, items, weights, work)
        for i, u in solution.items():
            result[i] = dag.apply(result.get(i, 0), u, True)
    return result
