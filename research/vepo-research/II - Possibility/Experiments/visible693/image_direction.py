"""Derive edit directions and exact Hamming prices from three efficient XOR sets."""

from collections import defaultdict

from attached_rules import TRUE
from image_policy import implies
from migration_check import require
from order_blocks import Work
from price_pruning import refuted
from repair_rules import scope


# Six disjoint 3000-coordinate endpoint ranges, then observations, then mismatch flags.
def copy(t, k):
    return t if abs(t) == TRUE else t + (3000*k if t > 0 else -3000*k)


def activity(j):
    return 30000+j


def mismatch(i, k):
    return 40000+3000*k+i


def necessary(policy, work):
    """If undoing a flip is legal and causes no new difference, it dominates."""
    rows = set()
    next_id = 52000

    def add(*q):
        terms = set(q) - {-TRUE}
        if TRUE not in terms and all(-i not in terms for i in terms):
            work.charge("encode", len(terms), 2000000)
            rows.add(tuple(sorted(terms)))

    def witness(terms):
        nonlocal next_id
        next_id += 1
        require(next_id < TRUE)
        for t in terms:
            add(-next_id, t)
        return next_id

    probes = set().union(*(scope(policy.obs[j]) for j in policy.paid))
    for k, (_, delta, _) in enumerate(policy.records):
        old, new = 2*k, 2*k+1
        blockers = defaultdict(list)
        for r in policy.base:
            add(*(copy(t, old) for t in r))
        for r in sorted(policy.final):
            add(*(copy(t, new) for t in r))
            for t in r:
                if abs(t) in probes:
                    terms = {copy(t, new)} | {-copy(i, new) for i in r if i != t}
                    blockers[abs(t)].append(witness(terms))
        for j, q in policy.obs.items():
            z = activity(j)
            for endpoint, b in [(old, z), (new, -z if j in delta else z)]:
                for i in q:
                    add(-b, copy(i, endpoint))
                add(b, *(-copy(i, endpoint) for i in q))
            if j in delta:
                add(*(mismatch(i, k) for i in scope(q)))
            elif len(scope(q)) == 2:
                # Undo makes an unchanged inactive conjunction true. The other
                # literal must also have flipped, or it was true initially.
                for t, i in (q, q[::-1]):
                    if abs(t) in probes:
                        terms = {-z, -copy(t, new), copy(i, new), mismatch(abs(i), k)}
                        blockers[abs(t)].append(witness(terms))
        for i in policy.anchor:
            u, v, b = copy(i, old), copy(i, new), mismatch(i, k)
            add(-u, v, b)
            add(u, -v, b)
            add(-u, -v, -b)
            add(u, v, -b)
            if i in probes:
                add(-b, *blockers[i])
    return rows, probes


def force(policy, work):
    rows, probes = necessary(policy, work)
    tests = {activity(j) for j in policy.paid}
    tests.update(mismatch(i, k) for k in range(3) for i in probes)
    for _ in range(4):
        trials = [t for i in sorted(tests) for t in (i, -i)]
        hits = refuted(sorted(rows), [(i,) for i in trials], work)
        learned = {-i for i, ok in zip(trials, hits) if ok}
        if not learned:
            break
        rows.update((t,) for t in learned)
        tests -= set(map(abs, learned))
    implies(rows, {(mismatch(i, k),) for k, (_, _, m) in enumerate(policy.records)
                   for i in m}, work)

    # Two mutually supporting flips evade individual undo. Restore both on the
    # first output. If old 615 were absent, every affected final clause would hold.
    undo = {989, 995}
    require(undo <= policy.records[0][2])
    touched = {j for j, q in policy.obs.items() if scope(q) & undo}
    require(615 in touched and touched <= policy.records[0][1])
    implied = {tuple(copy(i, 0 if abs(i) in undo else 1) for i in q)
               for q in policy.final if scope(q) & undo}
    implies(rows | {(-activity(615),)}, implied, work)
    rows.add((activity(615),))
    signs = {(activity(j) if j in policy.active else -activity(j),) for j in policy.paid}
    implies(rows, signs, work)
    return rows | signs


def directions(policy):
    work = Work()
    rows = force(policy, work)
    # Derive a common input from the second final assignment. Under this
    # assignment all three masks attain their forced minimum distances.
    _, effect, mask = policy.records[1]

    def old(t):
        return copy(-t if abs(t) in mask else t, 3)

    targets = {tuple(map(old, q)) for q in policy.common}
    for j, q in policy.obs.items():
        if not mask.isdisjoint(scope(q)):
            targets.update((-activity(j), old(i)) for i in q)
            targets.add((activity(j), *(-old(i) for i in q)))
        else:
            require(j not in effect)
    # Rows already present in the joint theory need no separate probes.
    targets = {tuple(sorted(set(q) - {-TRUE})) for q in targets if TRUE not in q}
    implies(rows, targets - rows, work)
    return work
