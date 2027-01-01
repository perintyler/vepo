"""Recover a read-once word plan from linearly many exact output queries."""

from collections import Counter
from itertools import combinations

from once import _emit, _orient, _schedule, _window


def learn_once(names, observe, *, work=None):
    """Learn the output for all settings of the supplied named bits.

    Requires a promise of one fixed but unknown read-once order and
    hashable tokens. observe receives a frozenset of enabled names and
    returns an iterable of tokens. At most 6k+2 distinct queries, in
    three batches. Success does not certify the oracle promise.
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
    if any(len(w) < len(base) for w in single.values()):
        raise ValueError('inconsistent lengths')
    windows = {n: _window(base, w) for n, w in single.items() if w != base}
    # Any total token order works. No ordering on user objects required.
    codes = {}
    for word in single.values():
        for token in word:
            codes.setdefault(token, len(codes))
    for token in base:
        codes.setdefault(token, len(codes))

    def pair(i, j):
        plan = _schedule(base, single, windows, (i, j))
        return tuple(codes[t] for t in _emit(plan, {i, j}))

    forced = {n: set() for n in windows}
    groups = {n: (set(), set()) for n in windows}
    for i, j in combinations(windows, 2):
        work['pairs'] += 1
        if windows[i][1] > windows[j][0]:
            forced[i].add(j)
        elif windows[j][1] > windows[i][0]:
            forced[j].add(i)
        else:
            left, right = pair(i, j), pair(j, i)
            if left != right:
                groups[i][left < right].add(j)
                groups[j][right < left].add(i)

    trials = {}
    for i, parts in groups.items():
        trials[i] = [(group, ask(flips ^ group), ask(flips ^ group ^ {i}))
                     for group in parts if group]

    cursor = 0
    shifts = Counter()

    def ready(i):
        if forced[i] or cursor > windows[i][0]:
            return False
        end = max(cursor, windows[i][1])
        replacement = single[i][cursor:end + windows[i][2]]
        for j, (_, before, after) in enumerate(trials[i]):
            work['comparisons'] += 1
            d = shifts[i, j]
            if before[:cursor + d] + replacement + before[end + d:] != after:
                return False
        return True

    order = []
    remaining = dict.fromkeys(windows)
    while remaining:
        for i in remaining:
            if ready(i):
                break
        else:
            raise ValueError('inconsistent group observations')
        del remaining[i]
        order.append(i)
        cursor = max(cursor, windows[i][1])
        for n in remaining:
            forced[n].discard(i)
            for j, (group, _, _) in enumerate(trials[n]):
                if i in group:
                    shifts[n, j] += windows[i][2]
    return _orient(_schedule(base, single, windows, order), flips)
