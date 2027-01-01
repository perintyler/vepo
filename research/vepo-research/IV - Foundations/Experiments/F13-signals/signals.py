"""Exact value-of-observation bounds for tiny finite recruitment channels."""
from fractions import Fraction as Q
from math import prod


def _validate(channel, m, h):
    if type(m) is not int or type(h) is not int or not 1 <= m <= h:
        raise ValueError("require integer budgets 1 <= m <= h")
    rows = tuple(tuple(map(Q, row)) for row in channel)
    if not rows or not rows[0] or any(len(row) != len(rows[0]) or
                                      min(row) < 0 or sum(row) != 1 for row in rows):
        raise ValueError("expected a nonempty rectangular stochastic matrix")
    return rows


def bounds(channel, m, h):
    """Return L, sharp additive factor and worst submodular factor given L."""
    rows = _validate(channel, m, h)
    L = sum(map(max, zip(*rows)))
    q, r = divmod(h, m)
    return L, max(Q(1), m * L / h), 1 / (1 - (1 - 1 / L)**q * (1 - r / (m * L)))


def _allocations(n, m, left):
    if not n:
        yield ()
        return
    for k in range(max(0, left - (n - 1) * m), min(m, left) + 1):
        for tail in _allocations(n - 1, m, left - k):
            yield (k,) + tail


def _packing(matrix, objective):
    """Max c x with Ax <= 1, x >= 0. Exact simplex with Bland's rule."""
    n, d = len(matrix), len(objective)
    rows = [list(row) + [Q(i == j) for j in range(n)] + [Q(1)]
            for i, row in enumerate(matrix)]
    rows.append([-v for v in objective] + [Q(0)] * (n + 1))
    basis = list(range(d, d + n))
    while True:
        col = next((j for j, a in enumerate(rows[-1][:-1]) if a < 0), None)
        if col is None:
            break
        _, _, pivot = min((row[-1] / row[col], basis[i], i)
                          for i, row in enumerate(rows[:-1]) if row[col] > 0)
        scale = rows[pivot][col]
        rows[pivot] = [a / scale for a in rows[pivot]]
        for i, row in enumerate(rows):
            if i != pivot and row[col]:
                rows[i] = [a - row[col] * b for a, b in zip(row, rows[pivot])]
        basis[pivot] = col
    x = [Q(0)] * d
    for i, j in enumerate(basis):
        if j < d:
            x[j] = rows[i][-1]
    return rows[-1][-1], x, rows[-1][d:-1]


def certificate(channel, m, h):
    """Return exact factor and sparse primal and dual witnesses.

    All rows represent possible worlds. Columns are observation labels.
    A primal key is a nonempty label bitmask. A dual key allocates the
    blind budget among recommendations, each padded to size m.
    Exponential in the number of labels. See SIGNALS.md.
    """
    rows = _validate(channel, m, h)
    n = len(rows[0])
    masks = range(1, 1 << n)
    sets = [tuple(i for i in range(n) if mask >> i & 1) for mask in masks]
    costs = [max(sum(row[i] for i in active) for row in rows) for active in sets]
    budgets = list(_allocations(n, m, min(h, m * n)))
    hits = [[1 - prod(Q(m - k[i], m) for i in active) for active in sets] for k in budgets]
    factor, x, y = _packing(hits, costs)
    return (factor, {mask: a for mask, a in zip(masks, x) if a},
            {k: a for k, a in zip(budgets, y) if a})
