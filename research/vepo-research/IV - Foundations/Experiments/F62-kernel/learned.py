"""Learn a correction for path multiplicities on a fixed-length byte graph."""
from fractions import Fraction as Q
from functools import cache

from frontier import _ANY
from segments import Segments
from support import Distinct, _Basis, _Index, _advance, _close, _dot


def _inverse(matrix):
    n = len(matrix)
    rows = [list(row) + [Q(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if rows[i][j]), None)
        if pivot is None:
            raise ArithmeticError("dependent reciprocal table")
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rows[j] = [x / rows[j][j] for x in rows[j]]
        for i in range(n):
            if i != j and rows[i][j]:
                rows[i] = [a - rows[i][j] * b for a, b in zip(rows[i], rows[j])]
    return [row[n:] for row in rows]


def _apply(row, matrix):
    return tuple(_dot(row, col) for col in zip(*matrix))


class _Joint(_Basis):
    def kernel(self, left, right):
        x, u, _ = left
        y, v, _ = right
        a = sum(w * y.get(i, 0) for i, w in x.items())
        return a + (a + a * a) * _dot(u, v)


def _test(graph, length, transition, scale, basis_limit):
    rows = [(_close(graph, {0: 1}), (1,), b"")]
    steps = []
    widths = [1]
    for i in range(length):
        basis = _Joint(2, basis_limit)
        step = []
        for x, u, p in rows:
            arcs = {}
            for b, y in _advance(graph, x):
                v = _apply(u, transition(i, b))
                arcs[b] = basis.insert((y, v, p + bytes([b])))
            step.append(arcs)
        steps.append(step)
        rows = basis.rows
        widths.append(len(rows))
    end = []
    for x, u, p in rows:
        f = sum(w for j, w in x.items() if j in graph.ends)
        value = f * u[0] * scale
        if f * value != f:
            return p, None
        end.append(int(value))
    return None, (steps, widths, end)


def _refine(word, left, right, transition, reciprocal, rank_limit):
    for i, b in enumerate(word):
        y = word[i + 1:]
        r = [reciprocal(q + y) for q in left[i + 1]]
        for p, row in zip(left[i], transition(i, b)):
            q = p + bytes([b])
            if _dot(row, r) != reciprocal(q + y):
                if len(left[i + 1]) >= rank_limit:
                    raise OverflowError("reciprocal table limit exceeded")
                left[i + 1].append(q)
                right[i + 1].append(y)
                return
    raise ArithmeticError("no independent extension for counterexample")


class LearnedSupport:
    """Rank distinct texts using a certified inverse on accepted words."""

    def __init__(self, graph, length, rank_limit, basis_limit):
        if (type(length) is not int or length < 0
                or type(rank_limit) is not int or rank_limit < 1
                or type(basis_limit) is not int or basis_limit < 1):
            raise ValueError("expected nonnegative length and positive limits")

        @cache
        def reciprocal(word):
            n = graph.counts([1 << b for b in word])[0]
            return Q(1, n) if n else Q(0)

        masks = [_ANY] * length
        counts = graph.counts(masks)
        self.rounds = 0
        if not counts[0]:
            self.steps = [[{}] for _ in range(length)]
            self.widths = [1] * (length + 1)
            self.end = (0,)
            self.ranks = (0,) * (length + 1)
            self.queries = 0
            return
        first = graph.select(masks, counts, 0).text
        if len(first) != length:
            raise ValueError("graph length mismatch")
        left = [[first[:i]] for i in range(length + 1)]
        right = [[first[i:]] for i in range(length + 1)]
        scale = reciprocal(first)
        while True:
            self.rounds += 1
            inverses = [_inverse([[reciprocal(p + y) for y in ys] for p in ps])
                        for ps, ys in zip(left, right)]

            @cache
            def transition(i, b):
                return [_apply([reciprocal(p + bytes([b]) + y) for y in right[i + 1]],
                               inverses[i + 1]) for p in left[i]]

            word, compiled = _test(graph, length, transition, scale, basis_limit)
            if word is None:
                self.steps, self.widths, self.end = compiled
                self.ranks = tuple(map(len, left))
                self.queries = reciprocal.cache_info().misses
                return
            _refine(word, left, right, transition, reciprocal, rank_limit)

    def restrict(self, masks):
        """Count and select with one 256-bit membership mask per byte."""
        return _Index(self, tuple(masks))


class Learned(Distinct):
    """Use a learned reciprocal instead of a bound on distinct multiplicities."""

    def __init__(self, sites, length, limit, *, rank_limit, basis_limit, cuts=None):
        if (type(rank_limit) is not int or rank_limit < 1
                or type(basis_limit) is not int or basis_limit < 1):
            raise ValueError("expected positive rank_limit and basis_limit")
        Segments.__init__(self, sites, length, limit, cuts=cuts)
        self.support = None
        self.distinct = 0
        if self.paths:
            self.support = LearnedSupport(self._graph, length, rank_limit, basis_limit)
            self.distinct = self.support.restrict([_ANY] * length).count
