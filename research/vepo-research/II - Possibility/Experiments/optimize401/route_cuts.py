"""Necessary temporary switch choices for a pair of feasible projections."""

from collections import defaultdict, deque
from itertools import product

from migration_check import require
from splice_proof import files


def literal(i, state):
    return i if i in state else -i


def mixed(edge, a, b):
    require(1 <= len(edge) <= 16 and edge <= (a ^ b))
    for signs in product((-1, 1), repeat=len(edge)):
        row = {i * sign for i, sign in zip(sorted(edge), signs)}
        if row & edge not in (a & edge, b & edge):
            yield row


def propagate(clauses, assumptions, work):
    """Return unit closure, or None for a conflict. No explanation index needed."""
    facts = set(assumptions)
    require(all(-x not in facts for x in facts))
    while True:
        before = len(facts)
        for row in clauses:
            work.charge("units", len(row))
            if not facts.intersection(row):
                rest = [x for x in row if -x not in facts]
                if not rest:
                    return None
                if len(rest) == 1:
                    facts.add(rest[0])
        if before == len(facts):
            return facts


def check(clauses, labels, groups, a, b, pools, work):
    """Recheck necessary changes. The quotient must come from the trusted extractor."""
    require(a | b <= labels.keys() and groups.keys() == labels.keys())
    raw = set()
    for i, members in groups.items():
        require(i in members and not raw.intersection(members))
        raw.update(members)
    total = 0
    used = set()
    for edge, pool in pools:
        require(edge <= (a ^ b) and files(edge, labels) > 2)
        require(pool and pool <= labels.keys() and not pool.intersection(used | (a ^ b)))
        used.update(pool)
        frozen = {literal(i, a) for i in pool}
        require(len(edge) >= 2)
        for setting in mixed(edge, a, b):
            require(propagate(clauses, setting | frozen, work) is None)
        total += min(len(groups[i]) for i in pool)
    return total


def index(clauses):
    occurrences = defaultdict(list)
    for c in clauses:
        require(len(c) >= 2)
        for x in c:
            occurrences[-x].append(c)
    return occurrences


def conflict(occurrences, setting, frozen, work):
    """Trace the first conflict to the agreeing variables assumed frozen."""
    reasons = {x: frozenset([abs(x)]) for x in frozen}
    reasons.update({x: frozenset() for x in setting})
    require(all(-x not in reasons for x in reasons))
    queue = deque(sorted(setting) + sorted(frozen))
    work.charge("seeds", len(queue))
    while queue:
        for row in occurrences[queue.popleft()]:
            work.charge("visits", len(row))
            if any(x in reasons for x in row):
                continue
            unknown = [x for x in row if -x not in reasons]
            if len(unknown) > 1:
                continue
            reason = frozenset().union(*(reasons[-x] for x in row if -x in reasons))
            if not unknown:
                return reason
            reasons[unknown[0]] = reason
            queue.append(unknown[0])
    return None


def learn(occurrences, labels, basis, a, b, work):
    """Pack disjoint pools. Failure to find a conflict gives no lower bound."""
    remaining = set(labels) - (a ^ b)
    result = []
    for edge in basis:
        if not edge <= (a ^ b):
            continue
        while remaining:
            frozen = {literal(i, a) for i in remaining}
            pool = set()
            for setting in mixed(edge, a, b):
                reason = conflict(occurrences, setting, frozen, work)
                if reason is None:
                    break
                pool.update(reason)
            else:
                require(pool and pool <= remaining)
                result.append((edge, frozenset(pool)))
                remaining.difference_update(pool)
                continue
            break
    return result
