"""Exact support counting for a small number of positive path counts."""
from fractions import Fraction as Q

from frontier import _ANY
from segments import Segments


class TooManyLevels(ValueError):
    """The displayed counts are witnessed on actual accepted strings."""


class _Basis:
    def __init__(self, degree, limit):
        self.rows = []
        self.inverse = []
        self.degree = degree
        self.limit = limit

    def kernel(self, x, y):
        return (1 + sum(v * y.get(i, 0) for i, v in x.items())) ** self.degree - 1

    def insert(self, x):
        """Return coordinates of the lifted x. Omitted trailing entries are zero."""
        k = [self.kernel(x, y) for y in self.rows]
        c = [sum(a * b for a, b in zip(row, k)) for row in self.inverse]
        residual = self.kernel(x, x) - sum(a * b for a, b in zip(k, c))
        if not residual:
            return tuple(c)
        if len(self.rows) >= self.limit:
            raise OverflowError("prefix basis limit exceeded")
        # Schur complement for the new Gram inverse.
        s = Q(1) / residual
        self.inverse = [[v + a * b * s for v, b in zip(row, c)] + [-a * s]
                        for row, a in zip(self.inverse, c)]
        self.inverse.append([-b * s for b in c] + [s])
        self.rows.append(x)
        return (0,) * len(c) + (1,)


def _close(graph, row):
    # Topological order counts each epsilon path once, including the empty path.
    for i, arcs in enumerate(graph.out):
        if i in row:
            for j, byte, _ in arcs:
                if byte is None:
                    row[j] = row.get(j, 0) + row[i]
    return row


def _advance(graph, row):
    targets = {}
    for i, weight in row.items():
        for j, byte, _ in graph.out[i]:
            if byte is not None:
                nxt = targets.setdefault(byte, {})
                nxt[j] = nxt.get(j, 0) + weight
    for byte, nxt in sorted(targets.items()):
        yield byte, _close(graph, nxt)


def _dot(row, col):
    return sum(a * b for a, b in zip(row, col))


def _integer(count):
    if count < 0 or int(count) != count:
        raise ArithmeticError("invalid support count")
    return int(count)


class Support:
    """Accept a frontier graph for a single fixed length, in topological order."""

    def __init__(self, graph, length, levels, limit):
        if (type(length) is not int or length < 0
                or type(levels) is not int or levels < 1
                or type(limit) is not int or limit < 1):
            raise ValueError("expected nonnegative length and positive levels and limit")
        rows = [_close(graph, {0: 1})]
        self.steps = []
        self.widths = [1]
        for _ in range(length):
            basis = _Basis(levels + 1, limit)
            self.steps.append([{b: basis.insert(x) for b, x in _advance(graph, row)}
                               for row in rows])
            rows = basis.rows
            self.widths.append(len(rows))
        counts = [sum(v for i, v in row.items() if i in graph.ends) for row in rows]
        self.levels = tuple(sorted(set(counts) - {0}))
        if len(self.levels) > levels:
            raise TooManyLevels(self.levels)
        self.end = tuple(int(x > 0) for x in counts)

    def restrict(self, masks):
        """Return a rank index for the specified byte membership masks."""
        return _Index(self, tuple(masks))


class _Index:
    def __init__(self, support, masks):
        if (len(masks) != len(support.steps)
                or any(type(m) is not int or not 0 <= m < 1 << 256 for m in masks)):
            raise ValueError("expected one 256-bit mask per byte")
        self.steps = support.steps
        self.masks = masks
        self.suffix = [support.end]
        for step, mask in zip(reversed(self.steps), reversed(masks)):
            tail = self.suffix[-1]
            self.suffix.append([sum(_dot(row, tail) for b, row in arcs.items()
                                    if mask >> b & 1) for arcs in step])
        self.suffix.reverse()
        self.count = _integer(self.suffix[0][0])

    def select(self, rank):
        if type(rank) is not int or not 0 <= rank < self.count:
            raise ValueError("invalid distinct text rank")
        prefix = (1,)
        text = bytearray()
        for i, (step, mask) in enumerate(zip(self.steps, self.masks)):
            tail = self.suffix[i + 1]
            groups = {}
            for weight, arcs in zip(prefix, step):
                if not weight:
                    continue
                for b, row in arcs.items():
                    if mask >> b & 1:
                        col = groups.setdefault(b, [0] * len(tail))
                        for j, v in enumerate(row):
                            col[j] += weight * v
            for b, row in sorted(groups.items()):
                size = _integer(_dot(row, tail))
                if rank < size:
                    text.append(b)
                    prefix = row
                    break
                rank -= size
            else:
                raise ArithmeticError("inconsistent rank index")
        return bytes(text)


class Distinct(Segments):
    """Keep the segmentation but sample a uniform text within every prefix."""

    def __init__(self, sites, length, limit, *, levels, rank_limit, cuts=None):
        if (type(levels) is not int or levels < 1
                or type(rank_limit) is not int or rank_limit < 1):
            raise ValueError("expected positive levels and rank_limit")
        super().__init__(sites, length, limit, cuts=cuts)
        self.support = None
        self.distinct = 0
        if self.paths:
            self.support = Support(self._graph, length, levels, rank_limit)
            self.distinct = self.support.restrict([_ANY] * length).count

    def _sample(self, prefix, randrange):
        masks = [_ANY] * self.length
        for i, mask, result in prefix:
            masks[i] &= mask if result else _ANY ^ mask
        index = self.support.restrict(masks)
        text = index.select(randrange(index.count))
        exact = [1 << b for b in text]
        return self._source.select(exact, self._source.counts(exact), 0)

    def waves(self, observe, randrange):
        """Use the FRONTIER.md protocol with uniform distinct text ranks."""
        yield from super().waves(observe, randrange)
