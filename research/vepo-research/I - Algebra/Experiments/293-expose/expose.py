"""Finite contexts distinguishing any two reduced parallel decision profiles."""
from dataclasses import dataclass

from pooled import join, project


@dataclass(frozen=True)
class Gate:
    """One promise task. Each read receives a tuple naming one physical bit."""
    at: int
    rounds_left: int
    width: int
    shares: int
    key: int

    @property
    def fallback(self):
        return self.key + 1 + self.shares * (1 + self.width * (self.rounds_left - 1))

    def accepts(self, read):
        """Direct fallback evaluator. All key bits zero promises this returns True."""
        parity = sum(read(('pad', j)) for j in range(self.key + 1))
        path = ()
        for _ in range(self.rounds_left - 1):
            address = 0
            for j in range(self.width):
                bit = sum(read(('address', path, j, i)) for i in range(self.shares)) % 2
                address = 2 * address + bit
            path += (address,)
        parity += sum(read(('leaf', path, i)) for i in range(self.shares))
        return parity % 2 == 0

    def allowed(self, read):
        return any(read(('key', j)) for j in range(self.key)) or self.accepts(read)


@dataclass(frozen=True)
class Test:
    gates: tuple
    worst: int
    designated: int

    def charges(self):
        return tuple(sum(g.key if g.at < t else g.fallback + (g.key if g.at == t else 0)
                         for g in self.gates) for t in range(1, len(self.gates)+1))


def expose(point):
    """POOLED point includes a repeated final cost. Return a succinct context."""
    if (len(point) < 2 or point[-2] != point[-1] or
            any(type(x) is not int or x < 0 for x in point)):
        raise ValueError("expected nonnegative integral profile ending with e,e")
    e = point[-1]
    if len(point) == 2:
        return Test((), e, e)
    r = len(point) - 1
    width = 1
    while True:
        gates = []
        key = 2 * max(point) + 1
        for t in range(1, r):
            gate = Gate(t, r-t, width, e+1, key)
            gates.append(gate)
            key = gate.fallback + point[t-1] - point[t]
        worst = sum(g.fallback for g in gates) + gates[0].key + point[0]
        if 2**width > worst:
            return Test(tuple(gates), worst, sum(g.key for g in gates) + e)
        width += 1


def separate(left, right):
    """Return a direction and an observable budget test, or None for equality."""
    for direction, a, b in ((True, left, right), (False, right, left)):
        for p in a:
            if not any(all(y <= x for y, x in zip(q, p, strict=True)) for q in b):
                return direction, p, expose(p)
    return None


def probe_three(points, box):
    """Efficient three-round specialization using OR and a promised parity."""
    a, b, e = box
    k = a + 1
    n = k + 1 + e
    size = 1 + k + b - a
    early = ((size, 1, 1, 1),)
    late = ((n, n, n, n), (n, n+k, k, k), (n+k, k, k, k))
    observed = project(join(join(points, early), late))
    return any(w <= n+k+1+b and d <= k+1+e for w, d in observed)
