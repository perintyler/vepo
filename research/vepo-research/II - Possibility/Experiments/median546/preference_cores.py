"""Find disjoint conflicts and count all extensions attaining their bound."""

from attached_inverse import satisfies
from attached_rules import TRUE
from migration_check import require
from ordinal_diagram import address, compile_index, min_fill


def soft(r, g, take):
    return [(r,), (g,)] if take else [(-r, -g)]


def conflict(C, T, order, w):
    """Trace the preference IDs sufficient for each unit implication."""
    reason = {TRUE: frozenset()}
    R = [(c, frozenset([j])) for j in order for c in T[j]] + [(c, frozenset()) for c in C]
    while True:
        out = []
        changed = False
        for c, why in R:
            w.charge('reason', len(c))
            if any((i in reason for i in c)):
                continue
            row = []
            for i in c:
                if -i in reason:
                    w.charge('merge', len(why) + len(reason[-i]))
                    why = why | reason[-i]
                else:
                    row.append(i)
            if not row:
                return why
            if len(row) == 1:
                reason[row[0]] = why
                changed = True
            else:
                out.append((row, why))
        if not changed:
            return None
        R = out


def discover(C, T, order, w):
    """Remove every member of a conflict before looking for the next."""
    result = []
    while True:
        S = conflict(C, T, order, w)
        if S is None:
            return result
        require(S)
        for j in sorted(S):
            if j in S:
                z = conflict(C, T, sorted(S - {j}), w)
                if z is not None:
                    S = z
        order = [j for j in order if j not in S]
        result.append(sorted(S))


def simplify_units(rows, w):
    """Independently verify the groups without relying on saved reasons."""
    fixed = {TRUE}
    while True:
        out = []
        units = set()
        for c in rows:
            w.charge('scan', len(c))
            if fixed.intersection(c):
                continue
            r = tuple((i for i in c if -i not in fixed))
            if not r:
                return None
            if len(r) == 1:
                if -r[0] in units:
                    return None
                units.add(r[0])
            else:
                out.append(r)
        if not units:
            return (fixed - {TRUE}, out)
        fixed.update(units)
        rows = out


def certify(clauses, preferences, weights, groups, variables, work):
    """Prove a unique pattern of losses, or decline the shortcut."""
    require(len(preferences) == len(weights) and all(v > 0 for v in weights))
    seen = set()
    lost = set()
    for group in groups:
        require(group and len(group) == len(set(group)) and not seen.intersection(group))
        require(all(0 <= j < len(weights) for j in group))
        seen.update(group)
        rows = clauses + [c for j in group for c in preferences[j]]
        require(simplify_units(rows, work) is None)
        cost = min(weights[j] for j in group)
        cheapest = [j for j in group if weights[j] == cost]
        if len(cheapest) != 1:
            return None
        lost.update(cheapest)

    wins = [c for j, pref in enumerate(preferences) if j not in lost for c in pref]
    result = simplify_units(clauses + wins, work)
    if result is None:
        return None
    forced, residual = result
    fixed = {abs(i): i > 0 for i in forced}
    free = variables - fixed.keys()
    graph = {i: set() for i in free}
    for clause in residual:
        scope = set(map(abs, clause))
        work.charge("edges_checked", len(scope)**2)
        for i in scope:
            graph[i].update(scope - {i})
    order, _ = min_fill(graph, work)
    index = compile_index(free, residual, order, work)
    if not index[0]:
        return None

    model = fixed | address(index, 0, work) | {TRUE: True}
    require(all(satisfies(c, model) for c in clauses))
    require(lost == {j for j, pref in enumerate(preferences)
                     if not all(satisfies(c, model) for c in pref)})
    return index, fixed, sorted(lost)
