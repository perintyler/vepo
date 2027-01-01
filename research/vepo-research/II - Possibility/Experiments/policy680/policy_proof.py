"""Check a two-sided certificate for the inverse of an entire priced repair frontier."""

from itertools import product

from attached_rules import TRUE
from lift_front import LiftFront
from migration_check import require
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import holds, scope, toggled, valid


def frontier(model, rows, callers, chunks, work):
    index = LiftFront(model, rows, callers, chunks)
    for key, n in index.work.items():
        work.charge(key, n, {"cells": 2000000, "states": 200000}.get(key, 40000000))
    if sum(p.count for p in index.plans.values()) > 512:
        raise OverflowError("policy frontier")
    return tuple((c, index.mask(c, i)) for c, plan in sorted(index.plans.items())
                 for i in range(plan.count))


def agreement(model, mandatory, choices, work):
    """Convert the union of agreement tests into one monotone formula in matching bits."""
    def fix(i):
        return i if model[i] else -i

    optional = sorted(set().union(*choices))
    require(choices and mandatory.isdisjoint(optional))
    require(mandatory | set(optional) <= model.keys())
    if len(optional) > 14 or len(choices) > 512:
        raise OverflowError("agreement truth table")
    failed = set()
    for bits in product((0, 1), repeat=len(optional)):
        s = frozenset(i for i, bit in zip(optional, bits) if bit)
        work.charge("choices", len(choices))
        if not any(q <= s for q in choices):
            failed.add(s)
    pins = sorted((fix(i),) for i in mandatory)
    cuts = sorted(tuple(fix(i) for i in optional if i not in s) for s in failed
                  if all(s | {i} not in failed for i in optional if i not in s))
    return pins + cuts


def require_activity(rows, model, q):
    if all(holds(model, t) for t in q):
        rows.update((t,) for t in q if t != TRUE)
    else:
        rows.add(tuple(-t for t in q))


def conditions(model, base, hard, callers, chunks, answers, work):
    """Necessary feasibility, directed changes, and blockers of single deletions."""
    feasible = set(base)
    directed = set()
    blockers = []
    terms = list(callers.values()) + [q for _, q, _ in chunks]
    for _, mask in answers:
        work.charge("post", len(hard) + len(terms))
        feasible.update(toggled(r, mask) for r in hard)
        for q in callers.values():
            if not mask.isdisjoint(scope(q)):
                # A touched conjunction cannot stay true.
                feasible.update(tuple(-t for t in r) for r in (q, toggled(q, mask)))
        for q in terms:
            if not mask.isdisjoint(scope(q)):
                require_activity(directed, model, q)
                require_activity(directed, model, toggled(q, mask))
        for i in sorted(mask):
            smaller = mask - {i}
            work.charge("deletions", len(hard) + len(terms))
            events = {frozenset(-t for t in toggled(r, smaller))
                      for r in hard if i in scope(r)}
            # A new difference must be active after undoing i, and must
            # involve another flip or it would equal the input activity.
            events.update(frozenset(toggled(q, smaller)) for q in terms
                          if i in scope(q) and not smaller.isdisjoint(scope(q)))
            work.charge("blockers", sum(map(len, events)), 2000000)
            blockers.append(events)
    return feasible, directed, blockers


def propagate(units, rows, blockers, work):
    """Intersect surviving alternatives in each necessary disjunction."""
    while True:
        if any(-i in units for i in units):
            return None
        state = simplify_units(rows + [(t,) for t in sorted(units)], work)
        if state is None:
            return None
        fixed, rows = state
        fixed.add(TRUE)
        false = {-t for t in fixed}
        units = fixed.copy()
        for events in blockers:
            work.charge("events", len(events))
            live = [s for s in events if s.isdisjoint(false)]
            if not live:
                return None
            units.update(frozenset.intersection(*live))
        if units == fixed:
            return fixed, rows


def prove_direction(feasible, directed, blockers, chunks, answers, work):
    """Force directed changes from optimality, without assuming their identities."""
    rows = sorted(feasible)
    todo = directed
    while True:
        state = propagate(set(), rows, blockers, work)
        require(state is not None)
        fixed, residual = state
        known = set(map(frozenset, residual))
        todo = {tuple(sorted(t for t in r if -t not in fixed))
                for r in todo if not fixed.intersection(r)}
        todo = {r for r in todo if frozenset(r) not in known and all(-t not in r for t in r)}
        forced = [r for r in sorted(todo)
                  if propagate(fixed | {-t for t in r}, residual, blockers, work) is None]
        if not forced:
            break
        rows.extend(forced)
    for r in sorted(todo):
        assumed = fixed | {-t for t in r}
        for price, mask in answers:
            work.charge("byte_bound", len(chunks))
            lower = sum(n for _, q, n in chunks if not mask.isdisjoint(scope(q))
                        and (set(q) <= assumed or set(toggled(q, mask)) <= assumed))
            if lower > price[1]:
                break
        else:
            raise ValueError("uncertified activity")


def prove_exclusions(common, tests, competitors, hard, callers, chunks, answers, work):
    """A feasible outsider with no strict reference dominator rules out equality."""
    rows = set(common)
    for clause in tests:
        state = simplify_units(sorted(rows | {(-t,) for t in clause}), work)
        rows.add(clause)
        if state is None:
            continue
        fixed, residual = state
        fixed.add(TRUE)
        known = set(map(frozenset, residual))
        mask = competitors.get(clause)
        require(mask is not None and all(mask != m for _, m in answers))

        def forces(r):
            work.charge("checks", len(r))
            return (not fixed.isdisjoint(r) or any(-t in r for t in r)
                    or frozenset(t for t in r if -t not in fixed) in known)

        def possible(q):
            if mask.isdisjoint(scope(q)):
                return False
            return not all(forces(tuple(-i for i in r)) for r in (q, toggled(q, mask)))

        require(all(forces(toggled(r, mask)) for r in hard))
        require(not any(possible(q) for q in callers.values()))
        costs = [(p, n) for p, q, n in chunks if possible(q)]
        upper = len({p for p, _ in costs}), sum(n for _, n in costs), len(mask)
        require(not any(c != upper and all(i <= j for i, j in zip(c, upper)) for c, _ in answers))
    return rows


class Policy:
    """Check once. Membership then needs only a CNF test on physical inputs."""

    def __init__(self, model, base, hard, callers, chunks, proof):
        self.work = work = Work()
        self.model = model.copy()
        hard = set(hard)
        require(valid(model, base))
        mandatory = frozenset(proof["mandatory"])
        choices = [frozenset(s) for s in proof["choices"]]
        competitors = {tuple(r): frozenset(s) for r, s in proof["competitors"]}
        require(all(s <= model.keys() for s in competitors.values()))
        tests = agreement(model, mandatory, choices, work)
        self.answers = answers = frontier(model, hard, callers, chunks, work)
        require(answers)
        reference = set(answers)
        for choice in choices:
            selected = mandatory | choice
            restricted = frontier(model, {r for r in hard if scope(r) <= selected},
                                  {j: q for j, q in callers.items() if scope(q) <= selected},
                                  [(p, q, n) for p, q, n in chunks if scope(q) <= selected], work)
            require(set(restricted) == reference)
            require(all(m <= selected for _, m in answers))
        feasible, directed, blockers = conditions(model, base, hard, callers, chunks, answers, work)
        require(valid(model, feasible | directed))
        prove_direction(feasible, directed, blockers, chunks, answers, work)
        rows = prove_exclusions(feasible | directed, tests, competitors, hard, callers,
                                chunks, answers, work)
        require(valid(model, rows))
        self.rows = tuple(sorted(rows))

    def matches(self, x):
        return (x.keys() == self.model.keys() and all(type(v) is bool for v in x.values())
                and valid(x, self.rows))
