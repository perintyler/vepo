"""Exact equality suites from public lengths and otherwise private words."""

from collections import Counter
from itertools import count

from linked import linked_difference
from once import _emit


def _slots(schema, names, cursor):
    result = []
    for g in schema:
        if len(g) == 3:
            names.add(g[0])
            sizes = g[1:]
        elif len(g) == 1:
            sizes = g
        else:
            raise ValueError('expected literal or choice lengths')
        words = []
        for size in sizes:
            if type(size) is not int or size < 0:
                raise ValueError('invalid length')
            words.append(tuple(next(cursor) for _ in range(size)))
        result.append((g[0], *words) if len(g) == 3 else tuple(words))
    return result


class _Classes:
    def __init__(self, n):
        self.parent = list(range(n))
        self.sizes = [1] * n
        self.n = n

    def root(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def merge(self, pairs):
        old = self.n
        for x, y in pairs:
            a, b = self.root(x), self.root(y)
            if a != b:
                if self.sizes[a] < self.sizes[b]:
                    a, b = b, a
                self.parent[b] = a
                self.sizes[a] += self.sizes[b]
                self.n -= 1
        return old - self.n

    def color(self, plan):
        return [((g[0],) if len(g) == 3 else ()) +
                tuple(tuple(map(self.root, w)) for w in (g[1:] if len(g) == 3 else g))
                for g in plan]


def _prune(tests, slots, target, work):
    for skip in reversed(list(tests)):
        classes = _Classes(slots)
        for s, pairs in tests.items():
            if s != skip:
                classes.merge(pairs)
                work['replayed_pairs'] += len(pairs)
                if classes.n == target:
                    break
        if classes.n == target:
            del tests[skip]


def _coalesce(plan):
    out = []
    for g in plan:
        if len(g) == 1 and not g[0]:
            continue
        if out and len(out[-1]) == len(g) and (len(g) == 1 or out[-1][0] == g[0]):
            h = out.pop()
            g = (h[0] + g[0],) if len(g) == 1 else (g[0], h[1] + g[1], h[2] + g[2])
        out.append(g)
    return out


def _witness(a, b, work):
    left, right = _coalesce(a), _coalesce(b)
    if left == right:
        work['identical'] += 1
        return None
    names = [g[0] for g in left if len(g) == 3]
    if (len(set(names)) == len(names)
            and names == [g[0] for g in right if len(g) == 3]):
        # Baseline equality is already enforced. Singleton ratios
        # determine every output when the orders are the same.
        for name in names:
            on = {name}
            work['singles'] += 1
            if _emit(left, on) != _emit(right, on):
                return {name: 1}
        return None
    return linked_difference(left, right, work=work)


def equality_suite(first, second, *, prune=True, work=None):
    """Return settings sufficient for equality of any filling of these shapes.

    Each stage is (length,) or (name, zero_length, one_length).
    Distinct positions hold arbitrary fixed tokens, even across plans.
    The returned tuple of frozensets gives enabled names for each test.
    If lengths disagree, a singleton suite forces a rejection. Pruning
    makes the suite inclusion-minimal. Lengths are expanded in unary.
    """
    if work is None:
        work = Counter()
    cursor = count()
    names = set()
    a = _slots(first, names, cursor)
    b = _slots(second, names, cursor)
    n = next(cursor)
    work['slots'] += n
    if len(_emit(a, ())) != len(_emit(b, ())):
        return (frozenset(),)
    slopes = Counter()
    for side, direction in ((a, 1), (b, -1)):
        for g in side:
            if len(g) == 3:
                slopes[g[0]] += direction * (len(g[2]) - len(g[1]))
    for i, delta in slopes.items():
        if delta:
            return (frozenset([i]),)
    classes = _Classes(n)
    tests = {}

    def add(s):
        x, y = _emit(a, s), _emit(b, s)
        assert len(x) == len(y)
        pairs = tuple(zip(x, y))
        work['aligned'] += len(pairs)
        if classes.merge(pairs):
            tests[s] = pairs

    for s in (frozenset(), frozenset(names)):
        add(s)
    while classes.n > 1:
        work['searches'] += 1
        assignment = _witness(classes.color(a), classes.color(b), work)
        if assignment is None:
            break
        s = frozenset(i for i, v in assignment.items() if v)
        before = classes.n
        add(s)
        assert classes.n < before
    work['components'] += classes.n
    work['before_prune'] += len(tests)
    if prune:
        _prune(tests, n, classes.n, work)
    return tuple(tests)
