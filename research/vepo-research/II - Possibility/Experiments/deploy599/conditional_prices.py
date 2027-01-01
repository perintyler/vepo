"""Compute an exact conditional payment lower bound by component-wise hitting."""

from collections import defaultdict
from functools import cache

from caller_diagrams import inverter
from migration_check import require
from order_blocks import Work
from overlap_cover import hit
from preference_cores import simplify_units


def validate(conditions, payers, variables, clauses, prefs, work):
    """A proof can use either direct refutation or both signs of switch 1627."""
    require(all(type(t) is int and abs(t) in variables for t in conditions))
    require(payers and len(set(payers)) == len(payers))
    require(all(type(j) is int and 0 <= j < len(prefs) for j in payers))
    rows = clauses + [(t,) for t in conditions] + [c for j in payers for c in prefs[j]]
    if simplify_units(rows, work) is not None:
        require(1627 in variables)
        for t in (1627, -1627):
            require(simplify_units(rows + [(t,)], work) is None)
        work["splits"] += 1


def activated(dag, proofs, seed, hints, prefs, work):
    guards = {}

    def add(conditions, payers):
        u = 1
        for t in conditions:
            u = dag.apply(u, proofs.get(t, 0))
        row = tuple(sorted(payers))
        guards[row] = dag.apply(guards.get(row, 0), u, True)

    # The original conditional clauses have already been checked by Retention.
    for _, items in seed.index.components:
        for required, payers in items:
            add([t for j in sorted(required) for t in seed.problem.chunks[j][2:4]], payers)
    for conditions, payers in hints:
        validate(conditions, payers, seed.index.reference, seed.clauses, prefs, work)
        add(conditions, payers)
    return guards


def components(rows):
    groups = []
    for row in sorted(rows):
        scope = set(row)
        items = [row]
        rest = []
        for ids, clauses in groups:
            if scope.isdisjoint(ids):
                rest.append((ids, clauses))
            else:
                scope.update(ids)
                items.extend(clauses)
        groups = rest + [(scope, items)]
    return groups


def dominated(rows, weights, work):
    """Find a strict replacement covering even the union of all incident rows."""
    incident = defaultdict(list)
    for row in rows:
        work.charge("index", len(row))
        for j in row:
            incident[j].append(row)
    for j in sorted(incident, key=lambda i: (-weights[i], i)):
        items = incident[j]
        work.charge("dominance", sum(map(len, items)))
        if (j,) in items:
            continue
        replace = {min((i for i in row if i != j), key=weights.__getitem__) for row in items}
        if sum(weights[i] for i in replace) < weights[j]:
            return j
    return None


def simplify(dag, guards, forced, weights, work):
    inv = inverter(dag)
    prepaid = dict(forced)

    def residual(rows, additions):
        result = {}
        for row, u in rows.items():
            for i in row:
                u = dag.apply(u, inv(additions.get(i, 0)))
            if u:
                result[row] = u
        return result

    rows = residual(guards, forced)
    while rows:
        j = dominated(rows, weights, work)
        if j is not None:
            reduced = defaultdict(int)
            for row, u in rows.items():
                rest = tuple(i for i in row if i != j)
                require(rest)
                reduced[rest] = dag.apply(reduced[rest], u, True)
            rows = reduced
            work["removed"] += 1
            continue
        units = {row[0]: u for row, u in rows.items() if len(row) == 1}
        if not units:
            break
        work["units"] += len(units)
        for i, u in units.items():
            prepaid[i] = dag.apply(prepaid.get(i, 0), u, True)
        rows = residual(rows, units)
    inv.cache_clear()
    return rows, prepaid


def local(dag, rows, group, weights, work):
    """Solve only reachable tuples of distinct residual activation predicates."""
    scope, items = group
    ids = sorted(scope)
    roots = tuple(sorted({rows[row] for row in items}))
    indices = [roots.index(rows[row]) for row in items]
    cells = Work()

    @cache
    def solve(state):
        work.charge("tuples", 1, 200000)
        cells.charge("entries", len(ids) + len(state), 400000)
        work["peak"] = max(work["peak"], cells["entries"])
        k = min(dag.nodes[u][0] for u in state)
        if k > dag.n:
            active = [row for j, row in zip(indices, items, strict=True) if state[j]]
            work["covers"] += 1
            _, _, paid = hit(active, weights, work)
            return tuple(int(i in paid) for i in ids)
        lo = solve(tuple(dag.nodes[u][1] if dag.nodes[u][0] == k else u for u in state))
        hi = solve(tuple(dag.nodes[u][2] if dag.nodes[u][0] == k else u for u in state))
        return tuple(dag.make(k, a, b) for a, b in zip(lo, hi, strict=True))

    result = dict(zip(ids, solve(roots), strict=True))
    solve.cache_clear()
    return result


def minimize(dag, guards, forced, weights, work):
    require(all(w > 0 for w in weights))
    rows, payment = simplify(dag, guards, forced, weights, work)
    seen = set()
    for group in components(rows):
        require(seen.isdisjoint(group[0]))
        seen.update(group[0])
        for i, u in local(dag, rows, group, weights, work).items():
            payment[i] = dag.apply(payment.get(i, 0), u, True)
    return payment
