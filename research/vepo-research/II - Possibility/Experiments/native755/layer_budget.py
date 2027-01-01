"""Derive consequences of one extra physical change without a global counter."""

from collections import Counter

from migration_check import require
from nearest_budget import payment_groups, prefix_limit
from nearest_reduce import Propagation
from preference_cores import simplify_units


def learn_units(rows, blocks, work):
    """A literal is impossible if its forced group overruns exceed one."""
    group = {i: j for j, (_, variables) in enumerate(blocks) for i in variables}
    for _ in range(4):
        state = simplify_units(rows, work)
        require(state is not None)
        fixed, tail = state
        used = Counter(group[t] for t in fixed if t in group)
        prop = Propagation(tail, work)
        learned = set()
        for i in sorted(set(map(abs, prop.incident))):
            for t in (i, -i):
                forced = prop.propagate([t])
                if forced is None:
                    learned.add(-t)
                    continue
                work.charge("bounds", len(forced)+len(blocks))
                extra = Counter(group[v] for v in forced if v in group)
                excess = sum(max(0, used[j]+extra[j]-fee)
                             for j, (fee, _) in enumerate(blocks))
                if excess > 1:
                    learned.add(-t)
        if not learned:
            return
        require(not any(-v in learned for v in learned))
        work.charge("learned", len(learned))
        rows.update(frozenset([v]) for v in learned)


def layer_budget(model, base, final, callers, observations, work):
    groups = payment_groups(model, base, final, callers, observations, work)
    if groups is None:
        return None
    distance, rows, flags, payments, mandatory, blocks, top = groups
    outside = payments-mandatory
    for _, local in blocks:
        require(local <= outside)
        outside -= local
    learn_units(rows, blocks+[(0, outside)], work)

    # A truthful marker assignment always exists. Gratuitous ones disappear
    # in hidden minimization. Every excess beyond one can be discarded.
    tokens = outside.copy()
    for fee, local in blocks:
        top, marker = prefix_limit(local, fee+1, top, rows, work)
        if marker is not None:
            tokens.add(marker)
    return distance, rows, flags, tokens
