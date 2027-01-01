"""Factored compatibility transforms and exact inversion on lattice flags."""

from collections import defaultdict
from fractions import Fraction
from math import prod


class Sweep:
    """Elements in a linear extension, bottom first. Caller supplies a finite lattice.

    Each row and column flag runs coarsest to finest. Column positions
    are reversed before joining. The default test accepts only top.
    """

    def __init__(self, elements, leq, h, scores=None):
        self.elements = tuple(elements)
        m = len(self.elements)
        if type(h) is not int or h <= 0 or m == 0:
            raise ValueError("empty problem")
        order = [[leq(x, y) for y in self.elements] for x in self.elements]
        if any(not order[i][i] or not order[i][-1] or any(order[i][:i])
               for i in range(m)):
            raise ValueError("expected linear extension")
        mu = [[0]*m for _ in range(m)]
        for i in range(m):
            mu[i][i] = 1
            for j in range(i+1, m):
                if order[i][j]:
                    mu[i][j] = -sum(mu[i][v] for v in range(i, j) if order[v][j])
        flags = [()]
        for _ in range(h):
            flags = [a+(i,) for a in flags for i in range(m)
                     if not a or order[i][a[-1]]]
        self.flags = tuple(tuple(self.elements[i] for i in a) for a in flags)
        if scores is None:
            scores = [[0]*(m-1)+[1]]*h
        if len(scores) != h or any(len(v) != m for v in scores):
            raise ValueError("invalid score array")
        self.ops = []
        # A zeta step is a list of input neighbors for each target,
        # numbered in triangular traversal order. Invert by substitution.
        higher, lower = [], []
        for j in range(h):
            blocks = defaultdict(list)
            for t, a in enumerate(flags):
                blocks[a[:j]+a[j+1:]].append(t)
            up, down = [], []
            for group in blocks.values():
                for t in group:
                    up.append((t, tuple(u for u in group if u != t and
                                        order[flags[u][j]][flags[t][j]])))
                for t in reversed(group):
                    down.append((t, tuple(u for u in group if u != t and
                                          order[flags[t][j]][flags[u][j]])))
            higher.append(('zeta', up))
            lower.append(('zeta', down))
        self.ops.extend(higher)
        meet = [tuple(mu[a[j+1]][a[j]] for a in flags) for j in range(h-1)]
        for r, values in enumerate(scores):
            coeff = [sum(x*y for x, y in zip(row, values)) for row in mu]
            self.ops.append(('scale', tuple(coeff[a[0]] for a in flags)))
            for j in range(h-r-1):
                self.ops.extend((lower[j], ('scale', meet[j]), higher[j]))
        self.ops.extend(reversed(lower))

    def determinant(self):
        return prod(v for op, data in self.ops if op == 'scale' for v in data)

    def transform(self, values, inverse=False):
        """Apply a row vector to the compatibility matrix or its rational inverse."""
        if len(values) != len(self.flags):
            raise ValueError("length")
        x = list(values)
        for op, data in (reversed(self.ops) if inverse else self.ops):
            if op == 'scale':
                if inverse:
                    if 0 in data:
                        raise ValueError("singular")
                    x = [Fraction(a)/b for a, b in zip(x, data)]
                else:
                    x = [a*b for a, b in zip(x, data)]
            elif inverse:
                for i, before in data:
                    x[i] -= sum(x[t] for t in before)
            else:
                y = x.copy()
                for i, before in data:
                    y[i] += sum(x[t] for t in before)
                x = y
        return tuple(x)
