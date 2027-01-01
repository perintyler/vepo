"""Polynomial-size total Boolean contexts for parallel-profile separation."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Selector:
    at: int
    depth: int
    width: int
    shares: int
    keys: int

    @property
    def pads(self):
        return self.keys + self.shares

    @property
    def work(self):
        return self.pads + self.shares * (1 + self.width * (self.depth - 1))

    @property
    def bits(self):
        if self.depth == 1:
            logical = 1
        else:
            logical = self.width + (2**self.width) * (1 + self.width * (self.depth - 2))
        return self.keys + self.pads + self.shares * logical

    def label(self, weight):
        k = self.keys
        if k % 2 == 0:
            return weight % k
        i = weight % (k + 1)
        if i == 2:
            return 0
        return i if i < 2 else i - 1

    def pointer(self, read):
        address = 0
        for layer in range(self.depth):
            size = 1 if layer == self.depth - 1 else self.width
            value = 0
            for j in range(size):
                parity = sum(read(('table', layer, address, j, i)) for i in range(self.shares))
                value = 2 * value + parity % 2
            address = value
        return address

    def accepts(self, read):
        weight = sum(read(('pad', j)) for j in range(self.pads)) + self.pointer(read)
        return bool(read(('key', self.label(weight))))


@dataclass(frozen=True)
class Context:
    gates: tuple
    worst: int
    designated: int

    def charges(self):
        return tuple(sum(g.keys if g.at < t else g.work + (g.keys if g.at == t else 1)
                         for g in self.gates) for t in range(1, len(self.gates)+1))


def context(point):
    """Expose a nonnegative integral POOLED vector with repeated last entry."""
    if (len(point) < 2 or point[-2] != point[-1] or
            any(type(x) is not int or x < 0 for x in point)):
        raise ValueError("invalid profile")
    r = len(point) - 1
    e = point[-1]
    if r == 1:
        return Context((), e, e)
    width = 1
    while True:
        gates = []
        keys = 2 * max(point) + 3
        for t in range(1, r):
            g = Selector(t, r-t, width, e+1, keys)
            gates.append(g)
            keys = g.work + 1 + point[t-1] - point[t]
        worst = point[0] + gates[0].keys - 1 + sum(g.work + 1 for g in gates)
        if 2**width > worst:
            return Context(tuple(gates), worst, e + sum(g.keys for g in gates))
        width += 1


def distinguish_total(left, right):
    """Return which task fits a separating context and the witness point."""
    for side, a, b in ((True, left, right), (False, right, left)):
        for p in a:
            if not any(all(x <= y for x, y in zip(q, p, strict=True)) for q in b):
                return side, p, context(p)
    return None
