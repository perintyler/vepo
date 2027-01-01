"""Price bases for ordered transformations and their coalesced writes."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, pairwise


def _value(term, x):
    return all(x[i] >= k for i, k in term)


@dataclass(frozen=True)
class Expansion:
    coefficients: dict
    queries: int

    def price(self, labels):
        """Requires an order-preserving assignment in the original domain."""
        return sum(w for m, w in self.coefficients.items() if _value(m, labels))


def recover(n, h, order, arity, quote):
    """Recover all chain-local prices of order at most arity from one chronology.

    Job identifiers 0..n-1 must be in topological order. The oracle must
    implement a promised integer sum of terms on chains. Dense reference
    inversion for small problems.
    """
    if any(type(k) is not int for k in (n, h, arity)) or n < 0 or h <= 0 or arity < 0:
        raise ValueError("invalid dimensions")
    later = [set() for _ in range(n)]
    for i, j in order:
        if not 0 <= i < j < n:
            raise ValueError("invalid order")
        later[i].add(j)
    for i in reversed(range(n)):
        for j in list(later[i]):
            later[i].update(later[j])
    samples = []
    for size in range(min(arity, h-1, n)+1):
        for jobs in combinations(range(n), size):
            if any(j not in later[i] for i, j in pairwise(jobs)):
                continue
            for levels in combinations(range(1, h), size):
                term = tuple(zip(jobs, levels))
                x = [0]*n
                for i, k in term:
                    x[i:] = [k]*(n-i)
                samples.append((tuple(x), term))
    coefficients = {}
    for x, m in sorted(samples):
        y = quote(x)
        if type(y) is not int:
            raise ValueError("expected integer quote")
        y -= sum(w for t, w in coefficients.items() if _value(t, x))
        if y:
            coefficients[m] = y
    return Expansion(coefficients, len(samples))


def intervals(n, cost):
    """Inclusion-exclusion for a chain. cost(i,j) takes inclusive endpoints."""
    def value(i, j):
        return 0 if i > j else cost(i, j)
    out = {}
    for i in range(n):
        for j in range(i, n):
            w = value(i, j)-value(i+1, j)-value(i, j-1)+value(i+1, j-1)
            if w:
                out[i, j] = w
    return out


@dataclass(frozen=True)
class Writes:
    n: int
    final: int
    order: tuple
    splits: tuple

    def price(self, labels):
        """Nonnegative integer labels. Return None for a path order violation."""
        if len(labels) != self.n or any(type(v) is not int or v < 0 for v in labels):
            raise ValueError("invalid phases")
        if any(labels[i] > labels[j] for i, j in self.order):
            return None
        return self.final+sum(w for i, j, w in self.splits if labels[i] < labels[j])


def writes(jobs):
    """Compile consistent per-path state transitions with one edit per job/path.

    States must be hashable. Include absence as a state. Callers are
    responsible for the prefix-incomparability and exact-guard contract.
    """
    paths = {}
    columns = defaultdict(list)
    order = set()
    n = 0
    for i, job in enumerate(jobs):
        n += 1
        for p, old, new in job:
            if p in paths:
                prev, state = paths[p]
                if prev == i or state != old:
                    raise ValueError("inconsistent path sequence")
                order.add((prev, i))
            paths[p] = (i, new)
            if new != old:
                columns[p, old].append((i, -1))
                columns[p, new].append((i, 1))
    weights = Counter()
    norm = 0
    for entries in columns.values():
        norm += sum(a for i, a in entries)**2
        for (i, a), (j, b) in combinations(entries, 2):
            weights[i, j] -= a*b
    return Writes(n, norm//2, tuple(sorted(order)),
                  tuple((i, j, w) for (i, j), w in sorted(weights.items()) if w))
