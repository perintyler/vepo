"""Compressed equality constraints for aligned private substrings."""

from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import gcd


@dataclass(frozen=True)
class Partition:
    size: int
    classes: int
    steps: tuple

    def label(self, index):
        """Return a dense component ID without expanding the original slots."""
        if type(index) is not int or not 0 <= index < self.size:
            raise IndexError(index)
        offset = 0
        for start, width, shift in self.steps:
            if shift:
                if index >= start:
                    index = start - 1 - (start - 1 - index) % shift
            else:
                if start <= index < start + width:
                    return offset + index - start
                if index >= start + width:
                    index -= width
                offset += width
        raise AssertionError('unassigned position')


def _merge(edges, work):
    periodic = sorted((a, b + w, b - a) for a, b, w in edges if b - a <= w)
    for (a, end, p), (b, last, q) in combinations(periodic, 2):
        work['overlaps'] += 1
        if min(end, last) - b >= p + q:
            edges.remove((a, a + p, end - a - p))
            edges.remove((b, b + q, last - b - q))
            period = gcd(p, q)
            edges.add((a, a + period, max(end, last) - a - period))
            return True
    return False


def _contract(n, edges, steps):
    intervals = sorted((x, x + w) for a, b, w in edges for x in (a, b))
    end = removed = 0
    gaps = []
    for start, stop in intervals + [(n, n)]:
        if start > end:
            gaps.append((start, removed + start - end))
            steps.append((end - removed, start - end, 0))
            removed += start - end
        end = max(end, stop)
    if gaps:
        stops = [r for r, _ in gaps]
        displacement = [0] + [d for _, d in gaps]

        def move(x):
            return x - displacement[bisect_right(stops, x)]
        edges = {(move(a), move(b), w) for a, b, w in edges}
    return n - removed, edges, removed


def _lower(start, cut, shift):
    if start < cut:
        return start
    return start - ((start - cut) // shift + 1) * shift


def partition(n, alignments, *, work=None, limit=200_000):
    """Equalities (a,b,w) identify [a,a+w) with [b,b+w) in order.

    Orientation-preserving Agol, Hass and Thurston orbit algorithm.
    See ORBIT.md. Never accepts an unfinished count.
    """
    if type(n) is not int or n < 0:
        raise ValueError('expected nonnegative size')
    edges = set()
    for a, b, w in alignments:
        if (any(type(x) is not int or x < 0 for x in (a, b, w))
                or max(a, b) + w > n):
            raise ValueError('invalid alignment')
        if a != b and w:
            edges.add((min(a, b), max(a, b), w))
    if work is None:
        work = Counter()
    work['runs'] += 1
    work['pairings'] += len(edges)
    runs = []
    for shift, a, end in sorted((b - a, a, a + w) for a, b, w in edges):
        if runs and runs[-1][0] == shift and runs[-1][2] >= a:
            _, a, last = runs.pop()
            end = max(end, last)
        runs.append((shift, a, end))
    edges = {(a, a + shift, end - a) for shift, a, end in runs}
    work['joined'] += len(runs)
    size = n
    classes = 0
    steps = []
    while n:
        if limit <= 0:
            raise OverflowError('orbit round limit')
        limit -= 1
        work['rounds'] += 1
        n, edges, removed = _contract(n, edges, steps)
        classes += removed
        if not n:
            break
        while _merge(edges, work):
            work['merges'] += 1
        a, cut, width = max(edges, key=lambda e: (e[1] + e[2], -e[1], -e[0]))
        assert cut + width == n
        shift = cut - a
        edges.remove((a, cut, width))
        changed = set()
        end = cut
        for x, y, w in edges:
            if y >= cut:
                work['transmit'] += 1
                x = _lower(x, cut, shift)
                y = _lower(y, cut, shift)
            if x != y:
                changed.add((min(x, y), max(x, y), w))
                end = max(end, max(x, y) + w)
        assert end < n
        steps.append((end, n - end, shift))
        if end > cut:
            changed.add((a, cut, end - cut))
        n, edges = end, changed
    return Partition(size, classes, tuple(steps))


@dataclass(frozen=True)
class Separator:
    quotient: Partition
    left: int
    right: int

    def bit(self, index):
        return int(self.quotient.label(index) == self.quotient.label(self.left))


def separate(n, known, requested, *, work=None):
    """Return a binary filling satisfying known but violating requested, or None."""
    known = tuple(known)
    requested = tuple(requested)
    part = partition(n, known, work=work)

    def fails(rules):
        return partition(n, known + rules, work=work).classes < part.classes

    if not fails(requested):
        return None
    while len(requested) > 1:
        mid = len(requested) // 2
        requested = requested[:mid] if fails(requested[:mid]) else requested[mid:]
    a, b, w = requested[0]
    while w > 1:
        mid = w // 2
        if fails(((a, b, mid),)):
            w = mid
        else:
            a, b, w = a + mid, b + mid, w - mid
    assert part.label(a) != part.label(b)
    return Separator(part, a, b)


def _blocks(plan, cursor):
    indexed = []
    for stage in plan:
        arms = []
        for w in stage if len(stage) == 1 else stage[1:]:
            arms.append((cursor, w))
            cursor += w
        indexed.append((stage[0], arms))
    return indexed, cursor


def _align(left, right, mask):
    def selected(plan):
        return iter(arms[int(len(arms) == 2 and i in mask)] for i, arms in plan)
    x, y = selected(left), selected(right)
    a = b = w = v = 0
    pairs = []
    while True:
        while not w:
            a, w = next(x, (0, -1))
        while not v:
            b, v = next(y, (0, -1))
        if min(w, v) < 0:
            return tuple(pairs) if w == v else None
        d = min(w, v)
        pairs.append((a, b, d))
        a, b, w, v = a + d, b + d, w - d, v - d


def alignments(first, second, settings):
    """Use after schema validation. None marks a length conflict."""
    left, start = _blocks(first, 0)
    right, n = _blocks(second, start)
    return n, {s: _align(left, right, s) for s in settings}


def orbit_suite(first, second, *, work=None, **options):
    """Prune a flat_suite basis augmented by both extremes. Preserve its risk."""
    from dataclasses import replace
    from flat import flat_suite

    if work is None:
        work = Counter()
    first, second = tuple(first), tuple(second)
    base = flat_suite(first, second, work=work, **options)
    names = frozenset(g[0] for plan in (first, second) for g in plan if len(g) == 3)
    n, tests = alignments(first, second, (frozenset(), names, *base.settings))
    for s, pairs in tests.items():
        if pairs is None:
            return replace(base, settings=(s,))

    def count(skip=None):
        edges = (e for s, pairs in tests.items() if s != skip for e in pairs)
        return partition(n, edges, work=work).classes

    work['slots'] += n
    work['basis'] += len(base.settings)
    target = count()
    if len(tests) > 3:
        seed = {s: tests[s] for s in (frozenset(), names)}
        edges = (e for pairs in seed.values() for e in pairs)
        if partition(n, edges, work=work).classes == target:
            work['bulk'] += len(tests) - len(seed)
            tests = seed
    for s in reversed(list(tests)):
        if count(s) == target:
            del tests[s]
    return replace(base, settings=tuple(tests))
