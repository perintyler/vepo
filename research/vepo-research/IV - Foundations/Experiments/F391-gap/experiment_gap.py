"""Exact decision loss from replacing one diagnostic. See EXPERIMENT_GAP.md."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Gap:
    loss: Fraction
    prior: tuple[Fraction, ...]
    rewards: tuple[tuple[Fraction, ...], ...]
    simulator: tuple[tuple[Fraction, ...], ...]
    pivots: int


def _row(row, width, *, distribution=True):
    if (type(row) is not tuple or len(row) != width or not width
            or any(type(x) not in (int, Fraction) or not 0 <= x <= 1 for x in row)
            or (distribution and sum(row) != 1)):
        raise ValueError("expected exact tuple in [0,1] with correct width and mass")
    return tuple(map(Fraction, row))


def _channel(rows, count=None):
    if (type(rows) is not tuple or not rows or type(rows[0]) is not tuple
            or (count is not None and len(rows) != count)):
        raise ValueError("expected a nonempty channel with matching row count")
    return tuple(_row(row, len(rows[0])) for row in rows)


def verify_gap(original, replacement, result):
    """Verify both bounds without optimizing. Invalid input or proof raises ValueError."""
    a = _channel(original)
    b = _channel(replacement, len(a))
    n, m = len(a[0]), len(b[0])
    if (type(result) is not Gap or type(result.loss) not in (int, Fraction)
            or not 0 <= result.loss <= 1 or type(result.rewards) is not tuple
            or len(result.rewards) != len(a)):
        raise ValueError("malformed gap certificate")
    prior = _row(result.prior, len(a))
    rewards = tuple(_row(row, n, distribution=False) for row in result.rewards)
    kernel = _channel(result.simulator, m)
    if len(kernel[0]) != n:
        raise ValueError("wrong simulator output width")

    def value(channel):
        return sum(max(sum(p * u[j] * x for p, u, x in zip(prior, rewards, column))
                       for j in range(n)) for column in zip(*channel))

    if value(a) - value(b) != result.loss:
        raise ValueError("menu does not attain the loss")
    for target, source in zip(a, b):
        simulated = (sum(x * y for x, y in zip(source, col)) for col in zip(*kernel))
        if sum(abs(x - y) for x, y in zip(target, simulated)) > 2 * result.loss:
            raise ValueError("simulator exceeds the loss")


def _solve(rows, costs, limit):
    """Maximize costs with nonnegative variables and <= rows ending in RHS."""
    width = len(costs)
    basis = [width + i for i in range(len(rows))]
    tableau = [row[:-1] + [Fraction(int(j == i)) for j in range(len(rows))] + row[-1:]
               for i, row in enumerate(rows)]
    objective = [-x for x in costs] + [Fraction()] * (1 + len(rows))
    for used in range(limit + 1):
        # Bland's rule for both choices, including displaced slacks.
        col = next((j for j, x in enumerate(objective[:-1]) if x < 0), None)
        if col is None:
            solution = [Fraction()] * len(objective)
            for j, row in zip(basis, tableau):
                solution[j] = row[-1]
            return solution[:width], objective[width:-1], objective[-1], used
        if used == limit:
            raise RuntimeError("diagnostic comparison pivot limit reached")
        _, _, leave = min((row[-1] / row[col], basis[i], i)
                          for i, row in enumerate(tableau) if row[col] > 0)
        pivot = tableau[leave]
        pivot = [x / pivot[col] for x in pivot]
        for i, row in enumerate(tableau):
            if i != leave and row[col]:
                tableau[i] = [x - row[col] * y for x, y in zip(row, pivot)]
        objective = [x - objective[col] * y for x, y in zip(objective, pivot)]
        tableau[leave] = pivot
        basis[leave] = col


def experiment_gap(original, replacement, *, pivot_limit=1000):
    """Worst loss over priors and [0,1] menus. Channels are tuples of rational rows."""
    if type(pivot_limit) is not int or pivot_limit < 1:
        raise ValueError("expected a positive integer pivot limit")
    a = _channel(original)
    b = _channel(replacement, len(a))
    d, n, m = len(a), len(a[0]), len(b[0])
    # Variables are prior, prior-weighted rewards in row order and B column values.
    width = d + d * n + m
    if width + 1 + d * n + m * n > 384:
        raise ValueError("diagnostic comparison exceeds small-tableau limit")
    zero, one = Fraction(), Fraction(1)
    rows = [[one] * d + [zero] * (width - d) + [one]]
    for i in range(d):
        for j in range(n):
            row = [zero] * (width + 1)
            row[d + i * n + j], row[i] = one, -one
            rows.append(row)
    for col in range(m):
        for j in range(n):
            row = [zero] * (width + 1)
            for i in range(d):
                row[d + i * n + j] = b[i][col]
            row[d + d * n + col] = -one
            rows.append(row)
    costs = [zero] * d + [x for row in a for x in row] + [-one] * m
    primal, dual, loss, used = _solve(rows, costs, pivot_limit)
    prior = primal[:d]
    prior[0] += one - sum(prior)
    rewards = tuple(tuple(primal[d + i * n + j] / p if p else zero for j in range(n))
                    for i, p in enumerate(prior))
    # Dual constraints give subprobabilities. Completing any deficit can only help
    # the upper bound on positive residual mass in each regime.
    kernel = []
    for start in range(1 + d * n, len(dual), n):
        row = dual[start:start + n]
        row[0] += one - sum(row)
        kernel.append(tuple(row))
    result = Gap(loss, tuple(prior), rewards, tuple(kernel), used)
    verify_gap(a, b, result)
    return result
