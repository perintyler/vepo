"""Exclude competitors on a small projection, then prove every excluded case loses."""

from itertools import product

from attached_rules import TRUE
from image_direction import directions
from image_front import ImageFront, signed
from image_policy import implies
from migration_check import require
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import labels, scope, toggled


def branch(policy, indices, active):
    return signed({j: policy.obs[j] for j in indices}, active)


def lower(policy, doc):
    """Full lifts are feasible in the projection at unchanged prices."""
    work = Work()
    coords, retained = set(doc["coordinates"]), set(doc["retained"])
    require(coords <= policy.anchor.keys() and policy.paid <= retained)
    require(1888 in retained and 1888 not in policy.active)
    local = (1852, 1880, 1882, 1883)
    require(retained.isdisjoint(local))
    require(all(scope(policy.obs[j]) <= coords for j in retained.union(local)))
    base = {q for q in policy.base if scope(q) <= coords}
    final = {q for q in policy.final if scope(q) <= coords}
    fixed = retained - {1888}
    implies(policy.region, branch(policy, fixed, policy.active), work)
    cases = [(retained, policy.active)]
    for bits in product((False, True), repeat=len(local)):
        active = {j for j, flag in zip(local, bits) if flag}
        cases.append((retained.union(local), (policy.active - set(local)) | active | {1888}))
    for ids, active in cases:
        conditions = branch(policy, ids, active)
        state = simplify_units(sorted(policy.region | conditions), work)
        if state is None:
            continue
        pins, _ = state
        model = policy.anchor | {abs(t): t > 0 for t in pins}
        require(labels(model, policy.obs) & ids == active & ids)
        order = sorted(ids)
        index = ImageFront(model, base, final, {j: policy.callers[j] for j in ids & policy.callers.keys()},
                           [policy.chunks[j] for j in order])
        effects = {(c, frozenset(order[i] for i in d)) for c, d in index.effects()}
        require(effects == policy.effects)
        work.charge("cases", 1)
        for k, n in index.work.items():
            work.charge(k, n)
    require(work["cases"] > 0)
    return work


def competitor(policy, conditions, mask, work):
    """Prove a feasible price bound not weakly dominated by any desired price."""
    state = simplify_units(sorted(policy.common | conditions), work)
    if state is None:
        return
    fixed, rows = state
    fixed.add(TRUE)
    known = set(map(frozenset, rows))

    def proven(q):
        work.charge("test", len(q))
        return (not fixed.isdisjoint(q) or any(-t in q for t in q)
                or frozenset(t for t in q if -t not in fixed) in known)

    require(mask <= policy.anchor.keys())
    require(all(proven(toggled(q, mask)) for q in policy.final))
    paths, amount = set(), 0
    for j, (p, q, n) in enumerate(policy.chunks):
        if scope(q).isdisjoint(mask):
            continue
        off = tuple(-i for i in q)
        if not proven(off) or not proven(toggled(off, mask)):
            require(j not in policy.callers)
            paths.add(p)
            amount += n
    upper = len(paths), amount, len(mask)
    require(not any(all(i <= j for i, j in zip(c, upper)) for c, d in policy.effects))


def exclusions(policy):
    work = Work()
    mask = policy.records[0][2]
    competitor(policy, branch(policy, {206}, {206}), mask - {186}, work)
    competitor(policy, branch(policy, {1125}, set()), mask - {1445}, work)
    all_on = {1888, 1880, 1882, 1883}
    for case in [set(), {1852}]:
        conditions = branch(policy, all_on | {1852}, all_on | case)
        change = {1485, 1497} if case else {1485, 1497, 2119}
        competitor(policy, conditions, mask ^ change, work)
    return work


def certify(policy, doc):
    return dict(direction=directions(policy), exclusions=exclusions(policy),
                relaxation=lower(policy, doc), projection=policy.projection(),
                minimum=policy.lower_bound(doc["pairs"]))
