"""Discover and certify small steps for every pair of satisfying assignments."""

from collections import defaultdict

from migration_check import require
from order_blocks import Work


def files(group, labels):
    return len(set().union(*(labels[v] for v in group)))


def peel(variables, clauses, work):
    """An isolated difference needs one critical clause of each polarity."""
    while variables:
        signs = set()
        for row in clauses:
            work.charge("peel", len(row))
            active = [x for x in row if abs(x) in variables]
            if len(active) >= 2:
                signs.update(active)
        kept = {i for i in variables if i in signs and -i in signs}
        if kept == variables:
            break
        variables = kept
    return variables


def obstruction(n, clauses, active, groups, work):
    """Necessary conditions for a wide pair with no permitted step from either end."""
    rows = set()

    def add(literals):
        row = set(literals)
        if not any(-x in row for x in row):
            rows.add(tuple(sorted(row)))

    def value(x, second):
        if second and abs(x) in active:
            return x + n if x > 0 else x - n
        return x

    # Slots i, n+i, 2n+i denote X_i, Y_i and their difference.
    incident = defaultdict(set)
    for j, row in enumerate(clauses):
        add(row)
        add(value(x, True) for x in row)
        for x in row:
            incident[abs(x)].add(j)
    for i in active:
        for a, b in ((i, i+n), (-i, -i-n)):
            add([a, b, -(2*n+i)])
            add([a, -b, 2*n+i])

    witness = 3*n
    for group in [{v} for v in sorted(active)] + list(groups):
        require(group and group <= active)
        crossing = set().union(*(incident[i] for i in group))
        outside = active - group
        for second in (True, False):
            choices = []
            for j in sorted(crossing):
                row = clauses[j]
                if not any(abs(x) in outside for x in row):
                    continue
                witness += 1
                choices.append(witness)
                # The hybrid falsifies the chosen clause. Each endpoint has
                # a true literal on its replaced side, which must differ.
                for x in row:
                    add([-witness, -value(x, (abs(x) in group) == second)])
                for inside in (True, False):
                    part = [x for x in row if abs(x) in active and (abs(x) in group) == inside]
                    add([-witness] + [2*n+abs(x) for x in part])
                    add([-witness] + [value(x, second != inside) for x in part])
            for i in group:
                add([-(2*n+i)] + choices)
    work.charge("encoded", sum(map(len, rows)), 1_000_000)
    return sorted(rows)


def propagate(n, rows, active, work):
    """Bit v means implied under the assumption X_v is false and Y_v true."""
    facts = defaultdict(int)
    for v in active:
        for x in (-v, n+v, 2*n+v):
            facts[x] = 1 << v
    bad = 0
    changed = True
    while changed:
        changed = False
        work.charge("passes", 1, 500)
        for row in rows:
            work.charge("read", len(row))
            # Track assumptions under which at most one literal is still possible.
            all_false, at_most_one = -1, 0
            for x in row:
                at_most_one = (at_most_one & facts[-x]) | all_false
                all_false &= facts[-x]
            bad |= all_false
            if not at_most_one & ~bad:
                continue
            prefix = [-1]
            for x in row:
                prefix.append(prefix[-1] & facts[-x])
            suffix = -1
            for i in reversed(range(len(row))):
                x = row[i]
                forced = prefix[i] & suffix & ~bad
                if forced & ~facts[x]:
                    changed = True
                    facts[x] |= forced
                    bad |= facts[x] & facts[-x]
                suffix &= facts[-x]
    return facts, bad


def discover(labels, clauses, work, *, width=8, hints=(), forbidden=(), augment=False):
    """Certify progress when differences contain none of the forbidden supports."""
    forbidden = tuple(frozenset(b) for b in forbidden)
    require(all(b and b <= labels.keys() for b in forbidden))
    require(type(width) is int and 1 <= width <= 8)
    require(labels and all(0 < v <= 15000 and 0 < len(row) <= width
                           for v, row in labels.items()))
    require(all(row and all(abs(x) in labels for x in row) for row in clauses))
    n = max(labels)
    active = peel(set(labels), clauses, work)
    tests = {frozenset(t) for t in hints}
    require(all(t and t <= labels.keys() and files(t, labels) <= width for t in tests))
    while files(active, labels) > width:
        work.charge("rounds", 1, 20)
        groups = {t & active for t in tests if len(t & active) > 1}
        rows = obstruction(n, clauses, active, sorted(groups, key=sorted), work)
        # An excluded support cannot reappear as differences shrink.
        for support in forbidden:
            if support <= active:
                work.charge("encoded", len(support), 1_000_000)
                rows.append([-(2*n+i) for i in sorted(support)])
        facts, bad = propagate(n, rows, active, work)
        remaining = set()
        work.charge("capacity", len(active)**2)
        for v in active:
            if not (bad >> v) & 1:
                possible = {i for i in active if not (facts[-(2*n+i)] >> v) & 1}
                if files(possible, labels) > width:
                    remaining.add(v)
        before = len(tests)
        work.charge("forced", len(remaining)**2)
        for v in remaining:
            tied = frozenset(i for i in remaining if (facts[2*n+i] >> v) & 1)
            if len(tied) > 1 and files(tied, labels) <= width:
                tests.add(tied)
        if remaining == active and len(tests) == before:
            if not augment or width != 2:
                raise ValueError("could not certify width-bounded steps")
            from itertools import combinations
            paths = sorted(set().union(*(labels[i] for i in active)))
            for size in (1, 2):
                for pair in combinations(paths, size):
                    work.charge("candidate", len(active), 1_000_000)
                    allowed = set(pair)
                    group = frozenset(i for i in active if labels[i] <= allowed)
                    if len(group) > 1:
                        tests.add(group)
            augment = False
        active = remaining
    return tests
