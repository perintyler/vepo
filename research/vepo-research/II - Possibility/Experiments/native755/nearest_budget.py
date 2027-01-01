"""Constrain a paired source formula to all its nearest physical witnesses."""

from itertools import combinations
from math import comb, inf

from attached_rules import TRUE
from lift_constraints import components, reachable
from migration_check import require
from preference_cores import simplify_units
from repair_rules import holds, valid


def encode(model, base, final, callers, observations, work):
    """Use old and new flips relative to model. Charge endpoints that disagree."""
    n = max(model, default=0)
    require(all(type(i) is int and i > 0 and type(b) is bool for i, b in model.items()))
    require(3*n < TRUE and valid(model, base))
    require(set(map(tuple, callers.values())) <= set(map(tuple, observations.values())))
    rows = set()

    def literal(t, offset):
        if abs(t) == TRUE:
            return t
        require(type(t) is int and abs(t) in model)
        return (-1 if holds(model, t) else 1)*(abs(t)+offset)

    def add(row):
        c = frozenset(row) - {-TRUE}
        work.charge("input", 1+len(c), 2000000)
        if TRUE not in c and not any(-i in c for i in c):
            rows.add(c)

    for theory, signals, offset in [(base, observations, 0), (final, callers, n)]:
        for row in theory:
            add(literal(t, offset) for t in row)
        for q in signals.values():
            terms = [literal(t, offset) for t in q]
            if all(holds(model, t) for t in q):
                for t in terms:
                    add([t])
            else:
                add([-t for t in terms])
    payments = {i+2*n for i in model}
    for i in model:
        add([-i, i+n, i+2*n])
        add([i, -i-n, i+2*n])
    physical = frozenset(rows)

    # Activity flags are absolute final labels. They need both implications.
    flags = set()
    for i, q in observations.items():
        j = TRUE+1+i
        flags.add(j)
        terms = [literal(t, n) for t in q]
        for t in terms:
            add([-j, t])
        add([j] + [-t for t in terms])
    return physical, rows, flags, payments, 3*n


def optimizer(payments, work):
    cache = {}

    def minimum(rows, depth=0):
        if depth > 400:
            raise OverflowError("minimum depth")
        if rows in cache:
            return cache[rows]
        work.charge("states", 1, 150000)
        work.charge("cells", sum(map(len, rows)), 2000000)
        wrong = [c for c in rows if min(c) > 0]
        if not wrong:
            return 0
        parts = list(components(rows, work))
        if len(parts) > 1:
            value = sum(minimum(part, depth+1) for part in parts)
        else:
            pivot = min(min(wrong, key=lambda c: (len(c), sorted(c))))
            value = inf
            for t in (pivot, -pivot):
                result = simplify_units(rows | {frozenset([t])}, work)
                if result is not None:
                    fixed, tail = result
                    active = reachable(frozenset(map(frozenset, tail)), work)
                    value = min(value, len(fixed & payments)+minimum(active, depth+1))
        cache[rows] = value
        return value

    return minimum


def at_most(variables, cap, top, rows, work):
    """Emit forbidden subsets for small constraints and prefix thresholds otherwise."""
    variables = sorted(variables)
    require(type(cap) is int and cap >= 0)
    if cap >= len(variables):
        return top

    def add(*terms):
        work.charge("budget", len(terms), 2000000)
        rows.add(frozenset(terms))

    if cap == 0 or comb(len(variables), cap+1) <= 250:
        for group in combinations(variables, cap+1):
            add(*(-i for i in group))
        return top

    return prefix_limit(variables, cap, top, rows, work)[0]


def prefix_limit(variables, cap, top, rows, work):
    """Limit true inputs and expose a marker forced on reaching the cap."""
    variables = sorted(variables)
    require(type(cap) is int and cap > 0)
    if cap > len(variables):
        return top, None

    def add(*terms):
        work.charge("budget", len(terms), 2000000)
        rows.add(frozenset(terms))

    prev = []
    for i in variables:
        curr = []
        for j in range(min(len(prev)+1, cap)):
            top += 1
            if top >= TRUE:
                raise OverflowError("threshold variable limit")
            if j < len(prev):
                add(-prev[j], top)
            if j:
                add(-prev[j-1], -i, top)
            else:
                add(-i, top)
            curr.append(top)
        if len(prev) == cap:
            add(-prev[-1], -i)
        prev = curr
    return top, prev[-1]


def payment_groups(model, base, final, callers, observations, work):
    physical, rows, flags, payments, top = encode(
        model, base, final, callers, observations, work)
    state = simplify_units(physical, work)
    if state is None:
        return None
    fixed, tail = state
    total = len(payments & fixed)
    blocks = []
    active = reachable(frozenset(map(frozenset, tail)), work)
    minimum = optimizer(payments, work)
    for part in components(active, work):
        local = {abs(t) for row in part for t in row} & payments
        fee = minimum(part)
        if fee == inf:
            return None
        work.charge("blocks", 1)
        blocks.append((fee, local))
        total += fee
    return total, rows, flags, payments, payments & fixed, blocks, top


def restrict_optima(model, base, final, callers, observations, work):
    groups = payment_groups(model, base, final, callers, observations, work)
    if groups is None:
        return None
    total, rows, flags, payments, allowed, blocks, top = groups
    for fee, local in blocks:
        allowed.update(local)
        top = at_most(local, fee, top, rows, work)
    # Clearing unreachable variables proves the bound. Only unreachable
    # payments must actually be false in every optimum.
    work["live"] = len(allowed)
    rows.update(frozenset([-i]) for i in payments-allowed)
    return total, rows, flags
