"""Prove a cover of all Pareto-optimal edit masks for one variable component."""

from itertools import product

from migration_check import require
from preference_cores import simplify_units
from price_pruning import TRUE, refuted
from repair_relation import transversals
from repair_rules import scope, toggled


def propagate(rows, signs, work, probe=()):
    if any(-t in signs for t in signs):
        return None
    result = simplify_units(rows+[(t,) for t in signs], work)
    if result is None:
        return None
    fixed, rest = result
    fixed.add(TRUE)
    tests = [t for t in probe if t not in fixed and -t not in fixed]
    if len(tests) > 4096:
        raise OverflowError("too many failed literal probes")
    blocked = refuted(rest, [(t,) for t in tests], work)
    fixed.update(-t for t, b in zip(tests, blocked, strict=True) if b)
    return fixed


def leq(a, b):
    """The optional last coordinate is a set of shared path identities."""
    return all(i <= j for i, j in zip(a, b, strict=True))


def threats(rows, callers, mask):
    for row in rows:
        if not mask.isdisjoint(scope(row)):
            yield "hard", tuple(-t for t in toggled(row, mask)), row
    for r in callers.values():
        if not mask.isdisjoint(scope(r)):
            yield "lost", r, r
            yield "new", toggled(r, mask), tuple(-t for t in r)


def bounds(old, final, chunks, mask, shared, work, upper):
    """Upper for mask alone or lower for all its completions."""
    work.charge("prices", len(chunks))
    paths = set()
    size = 0
    for path, row, n in chunks:
        off = any(-t in old for t in row)
        if upper:
            if mask.isdisjoint(scope(row)):
                continue
            if off and any(-t in old for t in toggled(row, mask)):
                continue
        else:
            gained = off and all(t in final for t in row)
            lost = all(t in old for t in row) and any(-t in final for t in row)
            if not (gained or lost):
                continue
        paths.add(path)
        size += n
    return len(mask), len(paths-shared), size, frozenset(paths & shared)


def cover(rows, guards, callers, chunks, shared, work):
    if len(guards) > 10:
        raise OverflowError("too many coupled guards")
    plan = {}
    post = rows+guards
    for flags in product((False, True), repeat=len(guards)):
        bad = tuple(g for g, flag in zip(guards, flags, strict=True) if flag)
        before = rows+[g for g in guards if g not in bad]
        trigger = {-t for g in bad for t in g}
        root = propagate(before, trigger, work)
        if root is None:
            continue
        fixes = {abs(t): -t for t in trigger}
        safe = []
        keep = set()

        def inspect(old, final, mask, initial):
            work.charge("inspect", len(post)+len(callers)+len(chunks))
            tests = list(threats(post, callers, mask))
            for _, r, _ in chunks:
                if mask.isdisjoint(scope(r)) or all(t in final for t in r):
                    continue
                # A completion may undo an activation at lower byte cost.
                pins = toggled(r, mask)
                if not any(-t in old for t in pins):
                    tests.append(("chunk", pins, tuple(-t for t in r)))
            if len(tests) > 4096:
                raise OverflowError("too many simultaneous threats")
            work.charge("checks", len(tests), 200000)
            blocked = refuted(before+[(t,) for t in old], [r for _, r, _ in tests], work)
            problems = [test for test, b in zip(tests, blocked, strict=True) if not b]
            if initial and all(kind == "chunk" for kind, _, _ in problems):
                safe.append(bounds(old, final, chunks, mask, shared, work, True))
            return problems

        def follow(old, final, mask, problems=None, depth=0):
            if depth > 80:
                raise OverflowError("conditional repair depth")
            work.charge("states", 1, 200000)
            work.charge("cells", len(mask)+len(bad), 2000000)
            lo = bounds(old, final, chunks, mask, shared, work, False)
            work.charge("comparisons", 2*len(safe))
            # Strict improvement in shared paths alone can vanish after union.
            if any(hi[:3] != lo[:3] and leq(hi, lo) for hi in safe):
                return
            keep.add(mask)
            if any(leq(hi, lo) for hi in safe):
                return
            if problems is None:
                problems = inspect(old, final, mask, False)
            for kind, pins, row in problems:
                if kind == "lost":
                    continue  # A mandatory flip permanently falsifies a caller factor.
                left = propagate(before, old | set(pins), work)
                if left is None:
                    continue
                for t in row:
                    if abs(t) in mask or -t in final:
                        continue
                    right = propagate(post, final | {t}, work)
                    if right is None:
                        continue
                    larger = mandatory(left, right)
                    require(mask < larger and abs(t) in larger)
                    follow(left, right, larger, depth=depth+1)

        # First collect all upper bounds valid over this entire old region.
        starts = []
        for hit in sorted(transversals(bad, work), key=lambda s: (len(s), sorted(s))):
            final = propagate(post, {fixes[i] for i in hit}, work, root)
            if final is None:
                continue
            mask = mandatory(root, final)
            require(hit <= mask)
            problems = inspect(root, final, mask, True)
            work.charge("stored", len(final)+len(mask)+len(problems), 2000000)
            starts.append((final, mask, problems))
        for final, mask, problems in starts:
            follow(root, final, mask, problems)
        plan[bad] = keep
    return plan


def mandatory(old, final):
    return frozenset(abs(t) for t in old if -t in final)
