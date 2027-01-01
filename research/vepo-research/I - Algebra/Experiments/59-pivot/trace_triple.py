"""All legal cuts of three traces under universal subsequence tests."""

from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import permutations

from trace_pair import _positions
from trace_plan import _advance


class _Minima:
    """Range minima with decreasing point updates."""

    def __init__(self, n, infinity):
        self.n = n
        self.infinity = infinity
        self.data = [infinity] * (2 * n)
        self.update(0, 0)

    def update(self, i, value):
        i += self.n
        while i and value < self.data[i]:
            self.data[i] = value
            i //= 2

    def minimum(self, start, stop):
        lo, hi = start + self.n, stop + self.n
        best = self.infinity
        while lo < hi:
            if lo & 1:
                best = min(best, self.data[lo])
                lo += 1
            if hi & 1:
                hi -= 1
                best = min(best, self.data[hi])
            lo //= 2
            hi //= 2
        return best


def _sweep(a, b, c, budget, work):
    """Exact greedy A finish, exact C occurrence, minimum B finish."""
    first, second = _positions(a), _positions(b)
    minima = _Minima(len(a) + 1, len(b) + 1)
    for token in c:
        row = []
        hits = second.get(token)
        if hits:
            positions = first.get(token, ())
            budget[0] -= len(positions)
            if budget[0] < 0:
                raise OverflowError('pivot cell limit exceeded')
            work['cells'] += len(positions)
            prev = 0
            for i in positions:
                p = minima.minimum(prev, i)
                prev = i
                j = bisect_right(hits, p)
                if j < len(hits):
                    row.append((i, hits[j]))
            # A predecessor must be strictly earlier in C.
            for i, end in row:
                minima.update(i, end)
        yield row


def _forced(a, b, c, budget, work):
    """Each B prefix length forces a minimum A prefix length."""
    reverse = list(_sweep(b[::-1], a[::-1], c[::-1], budget, work))
    force = [0] * (len(b) + 1)
    for row in _sweep(a, b, c, budget, work):
        # Latest B starts in descending order. For each lower bound on
        # that start, retain record maxima of the latest possible A start.
        starts = reverse.pop()
        stack = []
        t = 0
        for i, end in sorted(row, key=lambda p: -p[1]):
            while t < len(starts) and len(b) + 1 - starts[t][0] >= end:
                j, z = starts[t]
                t += 1
                g = len(a) + 1 - z
                while stack and -stack[-1][0] <= g:
                    stack.pop()
                stack.append((-g, len(b) + 1 - j))
            k = bisect_left(stack, (-i, len(b) + 1))
            work['lookups'] += 1
            if k:
                j = stack[k - 1][1]
                force[j] = max(force[j], i)
    for j in range(1, len(force)):
        force[j] = max(force[j], force[j - 1])
    return tuple(force)


def _closures(rules, source, work):
    """Least legal vector containing each source position, in one sweep."""
    cut = [0, 0, 0]
    result = [tuple(cut)]
    for pos in range(1, len(rules[source])):
        pending = [(source, pos)]
        while pending:
            i, p = pending.pop()
            if p > cut[i]:
                cut[i] = p
                work['raises'] += 1
                pending.extend(enumerate(rules[i][p]))
        result.append(tuple(cut))
    return result


def _chain(words, rules, work):
    posted = [_positions(w) for w in words]
    closed = [_closures(rules, i, work) for i in range(3)]
    cuts = [(0, 0, 0)]
    buckets = [[] for _ in range(1 + sum(map(len, words)))]
    buckets[0].extend(x for x in posted[0] if x in posted[1] and x in posted[2])
    for cost, tokens in enumerate(buckets):
        for x in tokens:
            work['candidates'] += 1
            proposals = []
            for j, p in enumerate(cuts[-1]):
                hits = posted[j][x]
                i = bisect_right(hits, p)
                if i == len(hits):
                    break
                proposals.append(closed[j][hits[i]])
            else:
                cut = tuple(map(max, *proposals))
                if sum(cut) > cost:
                    buckets[sum(cut)].append(x)
                else:
                    cuts.append(cut)
                    if cost + 1 < len(buckets):
                        buckets[cost + 1].append(x)
    return tuple(cuts)


@dataclass(frozen=True)
class TriplePlan:
    """One implication table per source, least boundaries and stage menus."""

    rules: tuple
    cuts: tuple
    stages: tuple

    def legal(self, cut):
        """Does independently recombining these prefixes and suffixes work?"""
        cut = tuple(cut)
        if len(cut) != 3 or any(type(i) is not int or not 0 <= i < len(row)
                                for i, row in zip(cut, self.rules)):
            raise ValueError('expected three in-range prefix lengths')
        return all(all(a >= b for a, b in zip(cut, row[i]))
                   for i, row in zip(cut, self.rules))


def compile_triple(a, b, c, *, max_cells=2_000_000, work=None):
    """Preserve all common subsequences of three hashable-token traces.

    Counts matched position pairs visited across all forward and reverse
    sweeps. The cap applies per call and excludes input and output storage.
    """
    if type(max_cells) is not int or max_cells < 0:
        raise ValueError('max_cells must be a nonnegative integer')
    budget = [max_cells]
    if work is None:
        work = Counter()
    words = tuple(map(tuple, (a, b, c)))
    columns = [[None] * 3 for _ in words]
    for i, w in enumerate(words):
        columns[i][i] = range(len(w) + 1)
    for i, j, k in permutations(range(3)):
        columns[j][i] = _forced(words[i], words[j], words[k], budget, work)
    rules = tuple(tuple(zip(*col)) for col in columns)
    cuts = _chain(words, rules, work)
    stages = []
    for start, end in zip(cuts, cuts[1:]):
        pieces = dict.fromkeys(w[l:r] for w, l, r in zip(words, start, end))
        minimal = []
        for word in sorted(pieces, key=len):
            if not any(_advance(word, v, 0) == len(v) for v in minimal):
                minimal.append(word)
        stages.append(tuple(minimal))
    return TriplePlan(rules, cuts, tuple(stages))
