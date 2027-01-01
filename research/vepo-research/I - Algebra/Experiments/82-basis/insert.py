"""Learn an unknown read-once word plan from exact output queries."""

from collections import Counter

from binary_normal import _primitive
from once import _emit, _orient, _schedule, _window


def learn_once(names, observe, *, work=None):
    """Return a plan from an oracle mapping sets of enabled names to words.

    Requires a promise that a fixed-order read-once plan exists. A
    successful return does not check the promise. Duplicate input names
    and certain witnessed inconsistencies raise ValueError.
    """
    if work is None:
        work = Counter()
    names = tuple(names)
    if len(set(names)) != len(names):
        raise ValueError('duplicate name')
    seen = {}

    def ask(bits):
        if bits not in seen:
            seen[bits] = tuple(observe(bits))
            work['queries'] += 1
            work['tokens'] += len(seen[bits])
        return seen[bits]

    initial = ask(frozenset())
    flips = frozenset(n for n in names if len(ask(frozenset([n]))) < len(initial))
    base = ask(flips)
    single = {n: ask(flips ^ {n}) for n in names}
    windows = {}
    color = {}
    for n, word in single.items():
        if word == base:
            continue
        if len(word) < len(base):
            raise ValueError('inconsistent lengths')
        p, e, d = windows[n] = _window(base, word)
        if e <= p:
            # Optional at the earliest possible cut. Two such shifts
            # commute precisely at the same cut with the same root.
            color[n] = e, _primitive(word[e:e + d], work)[0]
        else:
            color[n] = object()

    def agrees(order, observed):
        plan = _schedule(base, single, windows, order)
        return plan is not None and _emit(plan, set(order)) == observed

    def partition(run, n):
        # Locate n among the otherwise unordered names of one other color.
        observed = ask(flips ^ set(run) ^ {n})
        if agrees(run + [n], observed):
            return run, []
        if agrees([n] + run, observed):
            return [], run
        if len(run) == 1:
            raise ValueError('inconsistent pair')
        work['splits'] += 1
        m = len(run) // 2
        a, b = partition(run[:m], n)
        c, d = partition(run[m:], n)
        return a + c, b + d

    runs = []
    for n in windows:
        # Runs of the same color as n impose no constraint.
        others = [i for i, r in enumerate(runs) if color[r[0]] != color[n]]
        lo, hi = 0, len(others)
        while lo < hi:
            m = (lo + hi) // 2
            i = others[m]
            left, right = partition(runs[i], n)
            if not left:
                hi = m
            elif not right:
                lo = m + 1
            else:
                runs[i:i + 1] = [left, [n], right]
                break
        else:
            i = others[lo - 1] + 1 if lo else 0
            if i < len(runs) and color[runs[i][0]] == color[n]:
                runs[i].append(n)
            else:
                runs.insert(i, [n])
    work['runs'] += len(runs)
    plan = _schedule(base, single, windows, [n for r in runs for n in r])
    if plan is None:
        raise ValueError('inconsistent order')
    return _orient(plan, flips)
