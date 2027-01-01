"""Guarded variable elimination with resolution origins and witness recovery."""

from collections import defaultdict

from attached_rules import TRUE
from caller_diagrams import inverter
from caller_propagation import PAY
from migration_check import require


def residual(dag, known, payment, rows, work):
    """Partition unsatisfied contexts by the literals still undecided."""
    inv = inverter(dag)
    pending = defaultdict(int)
    origins = defaultdict(list)
    direct = []
    for row in rows:
        u = 1
        for t in row:
            value = payment.get(t-PAY, 0) if PAY <= t < TRUE else known[t]
            u = dag.apply(u, inv(value))
        if not u:
            continue
        parts = [(u, ())]
        for t in row:
            if abs(t) >= PAY:
                continue
            split = []
            for context, rest in parts:
                work.charge("split", 1, 100000)
                ruled_out = dag.apply(context, known[-t])
                open_here = dag.apply(context, inv(known[-t]))
                if ruled_out:
                    split.append((ruled_out, rest))
                if open_here:
                    split.append((open_here, rest + (t,)))
            parts = split
        source = tuple(sorted(set(row)))
        for context, rest in parts:
            key = tuple(sorted(set(rest)))
            if not key:
                direct.append((source, context))
            elif not any(-t in key for t in key):
                origins[key].append((context, (source,)))
                pending[key] = dag.apply(pending[key], context, True)
    inv.cache_clear()
    return pending, origins, direct


def resolvent(a, b, pivot):
    require(pivot in a and -pivot in b)
    return tuple(sorted((set(a) - {pivot}) | (set(b) - {-pivot})))


def eliminate(dag, pending, origins, work):
    """Project all remaining bits. Only empty resolvents represent failures."""
    rows = dict(pending)
    order = []
    while True:
        at = defaultdict(list)
        for row in rows:
            work.charge("pivot", len(row))
            for t in row:
                at[t].append(row)
        if not at:
            return order, rows.get((), 0)

        def degree(j):
            x, y = len(at[j]), len(at[-j])
            return x*y, x+y, j

        pivot = min(set(map(abs, at)), key=degree)
        order.append((pivot, [(r, rows[r]) for r in at[pivot]]))
        for a in at[pivot]:
            for b in at[-pivot]:
                work.charge("resolution", 1, 100000)
                context = dag.apply(rows[a], rows[b])
                if not context:
                    continue
                work.charge("resolvent_literals", len(a)+len(b), 1000000)
                row = resolvent(a, b, pivot)
                if any(-t in row for t in row):
                    continue
                rows[row] = dag.apply(rows.get(row, 0), context, True)
                origins[row].append((context, (pivot, a, b)))
        for row in at[pivot] + at[-pivot]:
            del rows[row]


def fill(dag, order, known, variables):
    """Choose true only where an active positive row needs the pivot."""
    inv = inverter(dag)
    values = defaultdict(int)
    for i, positive in reversed(order):
        needed = 0
        for row, context in positive:
            for t in row:
                if t != i:
                    false = inv(values[t]) if t > 0 else values[-t]
                    context = dag.apply(context, false)
            needed = dag.apply(needed, context, True)
        values[i] = needed
    result = {i: dag.apply(known[i], dag.apply(inv(known[-i]), values[i]), True)
              for i in variables}
    inv.cache_clear()
    return result
