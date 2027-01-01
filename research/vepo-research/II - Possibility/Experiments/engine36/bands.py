"""Exact counting and random access in complement-closed subset-sum bands."""

from collections import Counter
from dataclasses import dataclass
from heapq import heapify, heappop, heappush


@dataclass
class _Meter:
    updates: int = 0
    cells: int = 0
    visits: int = 0

    def step(self):
        if self.visits >= 1_000_000:
            raise OverflowError("rank query limit")
        self.visits += 1


def _coefficients(weights, meter):
    """Lower half of product(1 + z**weight), via logarithmic differentiation."""
    degree = sum(weights)
    size = degree // 2 + 1
    if degree > 100_000 or meter.cells + size > 100_000:
        raise OverflowError("coefficient storage limit")
    meter.cells += size
    mult = Counter(weights)
    coeff = [1 << mult.pop(0, 0)]
    # Ring w stores coefficients of R_w = P z**w / (1 + z**w).
    # j P_j = sum_w w m_w R_w(j), and R_w(j) = P_(j-w) - R_w(j-w).
    rings = [(w, w * m, [0] * w) for w, m in mult.items() if w < size]
    meter.updates += len(rings) * (size - 1)
    if meter.updates > 2_000_000:
        raise OverflowError("coefficient update limit")
    for j in range(1, size):
        numerator = 0
        for w, factor, ring in rings:
            if j >= w:
                slot = j % w
                ring[slot] = coeff[j - w] - ring[slot]
                numerator += ring[slot] * factor
        value, remainder = divmod(numerator, j)
        if remainder or value < 0:
            raise ArithmeticError("invalid subset count")
        coeff.append(value)
    return coeff


class _Part:
    def __init__(self, meter, weights, bit=None, left=None, right=None):
        self.left, self.right, self.bit = left, right, bit
        self.meter = meter
        self.weights = weights
        self.degree = sum(weights)
        self.coeff = _coefficients(weights, meter)

    def at(self, score):
        if not 0 <= score <= self.degree:
            return 0
        return self.coeff[min(score, self.degree - score)]

    def splits(self, score):
        start = max(0, score - self.right.degree)
        for a in range(start, min(score, self.left.degree) + 1):
            self.meter.step()
            yield a, self.left.at(a), self.right.at(score - a)

    def read(self, score, rank):
        if self.bit is not None:
            # A zero-weight leaf has two equal-score alternatives.
            return self.bit if score or rank else 0
        for a, u, v in self.splits(score):
            if rank < u * v:
                i, j = divmod(rank, v)
                return self.left.read(a, i) | self.right.read(score - a, j)
            rank -= u * v
        raise ArithmeticError("missing split")

    def locate(self, mask):
        if self.bit is not None:
            chosen = bool(mask & self.bit)
            return self.degree * chosen, int(chosen and not self.degree)
        a, i = self.left.locate(mask)
        b, j = self.right.locate(mask)
        rank = 0
        for x, u, v in self.splits(a + b):
            if x == a:
                return a + b, rank + i * v + j
            rank += u * v
        raise ArithmeticError("missing split")


class Band:
    """Index subsets with weight in [lower, sum(weights) - lower].

    Each nonnegative integer weight uses one bit, low bit first. Complement
    reverses address order. Construction and queries have explicit work caps.
    """

    def __init__(self, weights, lower):
        weights = tuple(weights)
        if (type(lower) is not int or len(weights) > 2000
                or any(type(w) is not int or w < 0 for w in weights)):
            raise ValueError("expected integer lower bound and up to 2000 nonnegative weights")
        meter = self._meter = _Meter()
        heap = [(w + 1, k, _Part(meter, (w,), 1 << k)) for k, w in enumerate(weights)]
        heapify(heap)
        serial = len(heap)
        if not heap:
            heap.append((1, 0, _Part(meter, (), 0)))
        while len(heap) > 1:
            a, _, left = heappop(heap)
            b, _, right = heappop(heap)
            parent = _Part(meter, left.weights + right.weights, None, left, right)
            heappush(heap, (a + b, serial, parent))
            serial += 1
        self._root = heap[0][2]
        self._low = max(0, lower)
        self._high = self._root.degree - self._low
        self.count = sum(self._root.at(i) for i in range(self._low, self._high + 1))

    def decode(self, rank):
        """Return the local subset at zero-based rank."""
        self._meter.visits = 0
        if type(rank) is not int or not 0 <= rank < self.count:
            raise IndexError("address outside band")
        for score in range(self._low, self._high + 1):
            self._meter.step()
            size = self._root.at(score)
            if rank < size:
                return self._root.read(score, rank)
            rank -= size
        raise ArithmeticError("missing score")

    def encode(self, mask):
        """Return a local subset's zero-based rank, rejecting outsiders."""
        self._meter.visits = 0
        if type(mask) is not int or mask < 0 or mask >> len(self._root.weights):
            raise ValueError("invalid subset")
        score, rank = self._root.locate(mask)
        if not self._low <= score <= self._high:
            raise ValueError("outside band")
        for x in range(self._low, score):
            self._meter.step()
            rank += self._root.at(x)
        return rank
