"""Signed unit proofs and checked completions over all subsets of caller demands."""

from collections import defaultdict, deque
from functools import cache

from attached_rules import TRUE
from caller_propagation import PAY
from guarded_reach import Diagram
from migration_check import require
from preference_cores import simplify_units


def compact(dag, roots):
    """Copy only the reachable part. Retain the same variable order."""
    result = Diagram(dag.n)

    @cache
    def copy(u):
        if u < 2:
            return u
        i, lo, hi = dag.nodes[u]
        return result.make(i, copy(lo), copy(hi))

    mapped = {j: copy(u) for j, u in roots.items()}
    copy.cache_clear()
    return result, mapped


def inverter(dag):
    @cache
    def invert(u):
        if u < 2:
            return 1 - u
        i, lo, hi = dag.nodes[u]
        return dag.make(i, invert(lo), invert(hi))

    return invert


def facts(rows, demands, work):
    """Orient by the all-demand closure. Every subset has a consistent subclosure."""
    full = simplify_units(rows + [(t,) for pair in demands for t in pair], work)
    require(full is not None)
    signs = full[0] | {TRUE}
    dag = Diagram(len(demands))
    roots = defaultdict(int)
    pending = deque()
    queued = set()
    watchers = defaultdict(list)

    def add(t, u):
        require(t in signs)
        v = dag.apply(roots[t], u, True)
        if roots[t] != v:
            roots[t] = v
            if t not in queued:
                queued.add(t)
                pending.append(t)

    add(TRUE, 1)
    for i, pair in enumerate(demands, 1):
        for t in pair:
            add(t, dag.literal(i))
    for row in rows:
        work.charge("orient", len(row))
        if TRUE in row:
            continue
        possible = [t for t in row if -t not in signs]
        if len(possible) != 1:
            continue
        head = possible[0]
        needs = tuple(sorted({-t for t in row if t != head}))
        if not needs:
            add(head, 1)
        for t in needs:
            watchers[t].append((needs, head))

    while pending:
        t = pending.popleft()
        queued.remove(t)
        work.charge("events", len(watchers[t]))
        for needs, head in watchers[t]:
            if roots[head] == 1 or not all(roots[j] for j in needs):
                continue
            u = 1
            for j in needs:
                u = dag.apply(u, roots[j])
            add(head, u)
    require(signs == {i for i, u in roots.items() if u})
    work["fact_nodes"] = len(dag.nodes)
    work["fact_apply"] = len(dag.ops)
    dag.ops.clear()
    return compact(dag, roots)


def propagate_unpaid(dag, proofs, payment, count, rows, work, history=None):
    """Extend the demand facts. Optionally log cumulative proof regions in order."""
    inv = inverter(dag)
    known = defaultdict(int, {t: u for t, u in proofs.items() if abs(t) < PAY or t == TRUE})
    for i in range(count):
        known[-PAY-i] = inv(payment.get(i, 0))
    clauses = [tuple(sorted(set(c))) for c in rows if TRUE not in c]
    watch = defaultdict(list)
    for k, row in enumerate(clauses):
        for t in row:
            watch[-t].append(k)
    pending = deque(range(len(clauses)))
    queued = set(pending)
    while pending:
        k = pending.popleft()
        queued.remove(k)
        row = clauses[k]
        work.charge("propagate", len(row)**2)
        if any(known[t] == 1 for t in row):
            continue
        possible = [t for t in row if not known[-t]]
        if len(possible) > 1:
            continue
        for t in possible or row:
            if abs(t) >= PAY:
                continue
            u = inv(known[-t])
            for j in row:
                if j != t:
                    u = dag.apply(u, known[-j])
            v = dag.apply(u, known[t], True)
            if v == known[t]:
                continue
            if history is not None:
                history[t].append((v, row))
            known[t] = v
            for j in watch[t]:
                if j not in queued:
                    queued.add(j)
                    pending.append(j)
    inv.cache_clear()
    return known


def complete(dag, proofs, payment, count, rows, reference, work):
    """Propose a witness. Every output is checked independently by certify()."""
    known = propagate_unpaid(dag, proofs, payment, count, rows, work)
    inv = inverter(dag)
    x = {j: inv(known[-j]) if bit else known[j] for j, bit in reference.items()}
    inv.cache_clear()
    return x


def certify(dag, x, payment, clauses, demands, prefs, forced, guards, work):
    """Check pointwise equality using canonical roots, including actual losses."""
    inv = inverter(dag)

    def sign(t):
        u = 1 if abs(t) == TRUE else x[abs(t)]
        return u if t > 0 else inv(u)

    def failure(row):
        work.charge("verify", len(row))
        u = 1
        for t in row:
            u = dag.apply(u, sign(-t))
        return u

    for row in clauses:
        require(failure(row) == 0)
    for i, pair in enumerate(demands, 1):
        for t in pair:
            require(dag.apply(dag.literal(i), sign(-t)) == 0)
    for i, group in enumerate(prefs):
        u = 0
        for row in group:
            u = dag.apply(u, failure(row), True)
        require(u == payment.get(i, 0))
    for i, u in forced.items():
        require(dag.apply(u, inv(payment.get(i, 0))) == 0)
    for row, u in guards.items():
        for i in row:
            u = dag.apply(u, inv(payment.get(i, 0)))
        require(u == 0)
    inv.cache_clear()
