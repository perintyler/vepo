"""Exact physical cuts and finest common-subsequence stages for two traces."""

from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass

from trace_plan import _advance


def _positions(word):
    rows = {}
    for i, x in enumerate(word, 1):
        rows.setdefault(x, []).append(i)
    return rows


def _earliest(a, b, work):
    """Minimum B finish for each exact greedy A finish, including empty."""
    after = _positions(b)
    last = {}
    ends = [0]
    # Surviving indices of suffix minima, increasing in index and value.
    stack = [0]
    for i, x in enumerate(a, 1):
        start = last.get(x, 0)
        best = ends[stack[bisect_left(stack, start)]]
        hits = after.get(x, ())
        p = bisect_right(hits, best)
        v = hits[p] if p < len(hits) else len(b) + 1
        while stack and ends[stack[-1]] >= v:
            stack.pop()
        stack.append(i)
        ends.append(v)
        last[x] = i
        work['finish_queries'] += 1
    return ends


def _forced(a, b, work):
    """Smallest required A prefix at each B cut. Both directions are needed."""
    queries = [[] for _ in range(len(b) + 2)]
    for i, j in enumerate(_earliest(a, b, work)):
        # j=0 is the empty prefix and j=len(b)+1 is unreachable.
        queries[j].append(i)
    reverse = _earliest(b[::-1], a[::-1], work)
    stacks = {}
    force = [0] * (len(b) + 1)
    for j in range(len(b), 0, -1):
        g = len(a) + 1 - reverse[len(b) + 1 - j]
        # From right to left keep record maxima per letter. Among eligible
        # positions the last surviving one is the earliest trigger.
        stack = stacks.setdefault(b[j - 1], [])
        while stack and -stack[-1][0] <= g:
            stack.pop()
        stack.append((-g, j))
        for i in queries[j]:
            t = bisect_left(stack, (-i, len(b) + 1))
            work['trigger_queries'] += 1
            if t:
                at = stack[t - 1][1]
                force[at] = max(force[at], i)
    for j in range(1, len(force)):
        force[j] = max(force[j], force[j - 1])
    return force


def _intervals(lower, back):
    """At A cut i the inequalities are lower[i] <= j and back[j] <= i."""
    high = 0
    rows = []
    for i, low in enumerate(lower):
        while high + 1 < len(back) and back[high + 1] <= i:
            high += 1
        rows.append((low, high))
    return tuple(rows)


def _closures(rows):
    # The least closed pair including event i uses the first feasible row
    # at or beyond i. Lower endpoints are nondecreasing.
    out = [None] * len(rows)
    current = None
    for i in reversed(range(len(rows))):
        low, high = rows[i]
        if low <= high:
            current = (i, low)
        out[i] = current
    return out


def _slice_cuts(a, b, first, second, work):
    # One pending candidate per shared symbol. Its coordinate sum can
    # only increase. Reschedule stale entries when their bucket is reached.
    left, right = _positions(a), _positions(b)
    buckets = [[] for _ in range(len(a) + len(b) + 1)]
    cuts = [(0, 0)]
    for x in left:
        if x in right:
            buckets[0].append(x)
    for cost, symbols in enumerate(buckets):
        for x in symbols:
            work['candidates'] += 1
            p, q = cuts[-1]
            i = bisect_right(left[x], p)
            j = bisect_right(right[x], q)
            if i == len(left[x]) or j == len(right[x]):
                continue
            u, v = first[left[x][i]]
            t, s = second[right[x][j]]
            boundary = max(u, s), max(v, t)
            if sum(boundary) > cost:
                buckets[sum(boundary)].append(x)
            else:
                # The next strict extension has strictly larger sum.
                cuts.append(boundary)
                if cost + 1 < len(buckets):
                    buckets[cost + 1].append(x)
    return tuple(cuts)


@dataclass(frozen=True)
class PairPlan:
    """Inclusive legal second-cut intervals, least boundaries and stage menus."""

    intervals: tuple
    cuts: tuple
    stages: tuple


def compile_pair(a, b, *, work=None):
    """Factor two immutable hashable-token traces in expected O(N log N) time.

    Equal universal subsequence guarantees permit synthetic combinations.
    Exact trace identity and provenance are outside this model. At first
    cut i, (lo, hi) = intervals[i] is empty when lo > hi. Only cuts in
    the returned canonical chain are used jointly. Final slack is omitted.
    """
    if work is None:
        work = Counter()
    a, b = tuple(a), tuple(b)
    lower = _forced(b, a, work)
    back = _forced(a, b, work)
    rows = _intervals(lower, back)
    cuts = _slice_cuts(a, b, _closures(rows), _closures(_intervals(back, lower)), work)
    stages = []
    for (i, j), (p, q) in zip(cuts, cuts[1:]):
        x, y = a[i:p], b[j:q]
        if len(x) > len(y):
            x, y = y, x
        stages.append((x,) if _advance(y, x, 0) == len(x) else (x, y))
    return PairPlan(rows, cuts, tuple(stages))
