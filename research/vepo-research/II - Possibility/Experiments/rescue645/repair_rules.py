"""Synthesize simultaneous guarded changes preserving exact signed observations."""

from collections import Counter

from attached_rules import TRUE
from migration_check import require
from price_pruning import refuted


def scope(row):
    return frozenset(abs(t) for t in row if abs(t) != TRUE)


def toggled(row, changes):
    return tuple(-t if abs(t) in changes else t for t in row)


def toggle(x, changes):
    return {i: (not b if i in changes else b) for i, b in x.items()}


def holds(x, t):
    return (abs(t) == TRUE or x[abs(t)]) == (t > 0)


def valid(x, rows):
    return all(any(holds(x, t) for t in row) for row in rows)


def labels(x, observations):
    return {j for j, row in observations.items() if all(holds(x, t) for t in row)}


def apply(x, program):
    y = x.copy()
    for guard, patch in program:
        if not valid(y, [guard]):
            require(patch)
            y.update({abs(t): t > 0 for t in patch})
    return y


def threats(rows, observations, guard, patch, work):
    """Necessary conditions on an old model for a patch to cause a failure."""
    work.charge("rows", len(rows)+len(observations))
    changed = scope(patch)
    require(len(changed) == len(patch) and set(guard).intersection(patch))
    trigger = tuple(-t for t in guard)
    for row in rows:
        if any(t in patch for t in row):
            continue
        if any(-t in patch for t in row):
            yield trigger + tuple(-t for t in row if abs(t) not in changed)
    for pair in observations.values():
        inside = [t for t in pair if abs(t) in changed]
        if not inside:
            continue
        if all(t in patch for t in inside):
            for t in inside:
                yield trigger + (-t,) + tuple(u for u in pair if abs(u) not in changed)
        else:
            yield trigger + tuple(pair)


def synthesize(rows, observations, guards, work):
    """A proof covers each update on all models of the already enforced prefix."""
    program = []
    prefix = list(rows)
    degree = Counter(t for row in guards for t in row)

    def candidates(guard):
        pivots = sorted(guard, key=lambda t: (-degree[t], abs(t), t))
        for t in pivots:
            yield (t,)
        for t in pivots:
            neighbors = Counter(u for r in prefix if -t in r for u in r
                                if abs(u) not in (abs(t), TRUE))
            for u in sorted(neighbors, key=lambda u: (-neighbors[u], abs(u), u)):
                yield t, u

    for guard in guards:
        require(guard and len(scope(guard)) == len(guard))
        if refuted(prefix, [tuple(-t for t in guard)], work)[0]:
            patch = ()
        else:
            for patch in candidates(guard):
                tests = []
                for test in threats(prefix, observations, guard, patch, work):
                    work.charge("cells", len(test), 2000000)
                    tests.append(test)
                if all(refuted(prefix, tests, work)):
                    break
            else:
                raise OverflowError("no certified one- or two-switch repair in this search")
        program.append((guard, patch))
        prefix.append(guard)
    return program


def excess_event(rows, observations, program, work):
    """Recognize one coupled guard and any disjoint free pairs.

    Return additional clauses defining exactly when the synthesized repair
    costs more than necessary. Decline other structures.
    """
    hard = [g for g, patch in program if len(patch) == 2]
    if len(hard) != 1:
        raise OverflowError("expected one paired update")
    guard = hard[0]
    require(len(guard) == 2)
    free = set()
    for row, patch in program:
        trigger = tuple(-t for t in row)
        if not patch:
            require(refuted(rows, [trigger], work)[0])
        elif len(patch) == 1:
            require(len(row) == 2 and free.isdisjoint(scope(row)) and patch[0] in row)
            free.update(scope(row))
        else:
            require(all(refuted(rows, [trigger+(t,) for t in patch], work)))
            require(free.isdisjoint(scope(patch)))
    require(all(free.isdisjoint(scope(row)) for row in [*rows, *observations.values(), guard]))
    require(all(free.isdisjoint(scope(p)) for _, p in program if len(p) == 2))

    def one(t):
        bit = {abs(t)}
        extra = [(-u,) for u in guard]
        extra.extend(toggled(r, bit) for r in rows if abs(t) in scope(r))
        for pair in observations.values():
            if abs(t) in scope(pair):
                for r in (pair, toggled(pair, bit)):
                    extra.append(tuple(-v for v in r))
        return extra

    possible = [one(t) for t in guard]
    surviving = [extra for extra in possible if not refuted(list(rows)+extra, [()], work)[0]]
    if len(surviving) != 1:
        raise OverflowError("event is not isolated by unit refutation")
    return surviving[0]
