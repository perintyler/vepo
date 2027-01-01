"""Validate a source repair product with conditional module reach and shared path charges."""

from itertools import combinations

from attached_rules import TRUE
from image_front import ImageFront, signed
from migration_check import require
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import holds, labels, scope, toggle, valid


HEADER = frozenset({290, 300, 301})
ITEMS = frozenset({293, 294, 295, 296, 298, 299})
DISCONNECT = frozenset({304, 2189})
MODULE = frozenset({197, 2188, 2189, *range(267, 310)})
RESERVE = {1952: 2205, 1953: 2207, 1969: 2211}


def subsets(group):
    for n in range(len(group)+1):
        for part in combinations(sorted(group), n):
            yield frozenset(part)


def term(model, switches, row):
    """Signed requirements on independent toggles for a conjunction to hold."""
    conditions = set()
    for t in row:
        i = switches.get(abs(t))
        if i is None:
            if not holds(model, t):
                return None
        else:
            conditions.add(-i if holds(model, t) else i)
    if any(-i in conditions for i in conditions):
        return None
    return frozenset(conditions)


def universal(model, switches, rows, work):
    for r in rows:
        work.charge("clause", len(r))
        require(term(model, switches, (-t for t in r)) is None)


def bill(policy, delta, mask):
    return (len({policy.chunks[j][0] for j in delta}),
            sum(policy.chunks[j][2] for j in delta), len(mask))


def charge(policy, choices, occupied, forbidden, before, work):
    """Each conflict forces bytes, a path and a mismatch outside both local relaxations."""
    owner = {}
    used = set(occupied)
    invariant = {j: q for j, q in policy.callers.items() if not before[j]}
    for i, (j, k, v, group) in choices.items():
        require({j, k} <= group <= policy.obs.keys() and not group & policy.callers.keys())
        require(i in scope(policy.obs[j]) and v in scope(policy.obs[k]))
        require(before[j] in ({i}, {-i}) and all(not before[t] for t in group - {j}))
        conflict = invariant | {t: policy.obs[t] for t in group}
        rows = policy.final | signed(conflict, policy.active ^ {j})
        require(simplify_units(sorted(rows), work) is None)
        path, _, size = policy.chunks[k]
        for t in group:
            name, _, n = policy.chunks[t]
            require(t == k or n > size)
            require(name not in forbidden and owner.setdefault(name, path) == path)

        support = set().union(*(scope(policy.obs[t]) for t in group))
        if i in RESERVE:
            # If gate 1654 drops, the final theory forces a distinct reserved
            # switch from false to true. Otherwise only the other terms can pay.
            gate, reserved = 1654, RESERVE[i]
            require(policy.obs[1338] == (TRUE, gate) and before[1338] == frozenset())
            require((gate, reserved) in policy.final)
            require(any(-reserved in q and before[t] == frozenset()
                        for t, q in policy.obs.items()))
            support = (support - {gate}) | {reserved}
        require(not support & used and {i, v} <= support)
        used.update(support)


def module(policy, x, ids, work):
    """Prove the two conditional minima for every setting of the three input bits."""
    variables = MODULE - ITEMS
    base = {r for r in policy.base if scope(r) <= variables}
    final = {r for r in policy.final if scope(r) <= variables}
    callers = {j: q for j, q in policy.callers.items() if j in ids}
    order = sorted(ids)
    chunks = [policy.chunks[j] for j in order]
    for header in subsets(HEADER):
        start = toggle(x, header)
        for off in (False, True):
            change = DISCONNECT if off else header
            delta = {i+39 for i in header} | ({331, 343} if off else set())
            require(delta <= ids)
            forced = (2189,) if off else (-2189,)
            local = ImageFront(start, base, final | {forced}, callers, chunks)
            actual = {(c, frozenset(order[i] for i in d)) for c, d in local.effects()}
            require(actual == {(bill(policy, delta, change), frozenset(delta))})
            for k, n in local.work.items():
                work.charge(k, n)


def lifts(policy, x, choices, passive, work):
    """Prove every candidate is attainable simultaneously over every remaining bit."""
    common = {i: i for i in passive.keys() | ITEMS}
    old = common | {i: i for i in choices}
    new = common.copy()
    for i, (_, _, v, _) in choices.items():
        if i != v:
            new.update({i: i, v: i})
    charged = {k: i for i, (_, k, _, _) in choices.items()}
    for header in subsets(HEADER):
        start = toggle(x, header)
        for off in (False, True):
            local = {i+39 for i in header} | ({331, 343} if off else set())
            for _, delta, mask in policy.records:
                y = toggle(start, mask | (DISCONNECT if off else header))
                universal(y, new, policy.final, work)
                for j, q in policy.obs.items():
                    work.charge("activities", len(q))
                    a, b = term(start, old, q), term(y, new, q)
                    if j in local | delta:
                        require(not a and not b and a != b)
                    elif off and j-39 in ITEMS:
                        require(a == {j-39} and b is None)
                    elif j in charged:
                        i = charged[j]
                        require((a or b) in ({i}, {-i}) and not (a and b))
                        require(all(holds(start, t) for t in q) == all(holds(y, t) for t in q))
                    else:
                        require(a == b)
                    if j in policy.callers:
                        require(a == b)


def verify(policy, doc, choices, passive):
    x = policy.witness(policy.anchor)
    require(x is not None)
    work = Work()
    core = set(doc["coordinates"])
    retained = set(doc["retained"])
    require(not core & MODULE and all(m <= core for c, d, m in policy.records))
    require(len(choices) == 34 and len(passive) == 310)
    inputs = HEADER | ITEMS | choices.keys() | passive.keys()
    require(len(inputs) == 353 and inputs <= x.keys())
    touched = set(choices) | {v for j, k, v, group in choices.values()}
    require(not (touched | passive.keys()) & (core | MODULE) and not touched & passive.keys())
    require(len({k for j, k, v, group in choices.values()}) == len(choices))
    require(len({v for j, k, v, group in choices.values()}) == len(choices))
    require(all(i == v or v not in choices for i, (_, _, v, _) in choices.items()))

    old = {i: i for i in inputs}
    universal(x, old, policy.base, work)
    before = {j: term(x, old, q) for j, q in policy.obs.items()}
    for i, j in passive.items():
        require(before[j] in ({i}, {-i}))
    require(not any(before[j] for j in retained))
    require(all(not before[j] for j in policy.callers))
    require(all(policy.obs[i+39] == (-2189, i) and before[i+39] == {i}
                for i in HEADER | ITEMS))
    require(all(policy.chunks[i+39][0] == policy.chunks[331][0] for i in ITEMS))
    paths = {policy.chunks[j][0] for j in retained}
    ids = {j for j, q in policy.obs.items() if scope(q) and scope(q) <= MODULE - ITEMS
           and policy.chunks[j][0] not in paths}
    require(all(not before[j] for j in ids - {i+39 for i in HEADER}))
    forbidden = paths | {policy.chunks[j][0] for j in ids}
    charge(policy, choices, core | MODULE, forbidden, before, work)
    module(policy, x, ids, work)
    lifts(policy, x, choices, passive, work)
    return x, work
