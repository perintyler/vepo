"""Exact expected worker capacity for batched identification. See WORKER_CAPACITY.md."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Capacity:
    order: tuple[int, ...]
    mixture: tuple[tuple[Fraction, tuple[int, ...]], ...]
    prices: tuple[Fraction, ...]
    peak: Fraction
    pivots: int


def _loads(tail, batches):
    # Units here are probes times the total input weight.
    result = []
    start = 0
    for count in batches:
        result.append(count * tail[start])
        start += count
    return result


def _cheapest(tail, prices):
    """Find the cheapest all-miss path, including pauses and trailing zeros."""
    last = len(tail) - 1
    costs = [prices[-1] * tail[i] * (last - i) for i in range(last + 1)]
    steps = [[last] * (last + 1)]
    for price in reversed(prices[:-1]):
        row = []
        values = []
        for i, weight in enumerate(tail):
            unit = price * weight
            value, stop = min((costs[j] + unit * (j - i), j)
                              for j in range(i, last + 1))
            row.append(stop)
            values.append(value)
        steps.append(row)
        costs = values
    start = 0
    path = []
    for row in reversed(steps):
        stop = row[start]
        path.append(stop - start)
        start = stop
    return costs[0], tuple(path)


def _pivot(inverse, direction):
    # The unit RHS is perturbed lexicographically by distinct infinitesimals.
    def key(i):
        row = inverse[i]
        return tuple(x / direction[i] for x in (sum(row), *row))

    leave = min((i for i, x in enumerate(direction) if x > 0), key=key)
    pivot = [x / direction[leave] for x in inverse[leave]]
    for i, d in enumerate(direction):
        if d and i != leave:
            inverse[i] = [x - d * y for x, y in zip(inverse[i], pivot)]
    inverse[leave] = pivot
    return leave


def worker_capacity(weights, rounds, *, pivot_limit=1000):
    """Minimize peak expected probes per copy for certain identification.

    Each candidate weight is a positive integer. Stop on a hit at round end.
    A pivot cap raises RuntimeError before returning an uncertified result.
    """
    if (type(weights) is not tuple or len(weights) < 2
            or any(type(w) is not int or w <= 0 for w in weights)):
        raise ValueError("expected at least two positive integer weights")
    if type(rounds) is not int or rounds < 1:
        raise ValueError("expected positive integer rounds")
    if type(pivot_limit) is not int or pivot_limit < 1:
        raise ValueError("expected a positive integer pivot limit")

    order = tuple(sorted(range(len(weights)), key=lambda i: -weights[i]))
    tail = [sum(weights)]
    for i in order[:-1]:
        tail.append(tail[-1] - weights[i])

    # Packing form: maximize total path mass with each scaled load <= 1.
    # None denotes a basic slack, whose objective coefficient is zero.
    basis = [None] * rounds
    inverse = [[Fraction(int(i == j)) for j in range(rounds)] for i in range(rounds)]
    for used in range(pivot_limit + 1):
        dual = [sum((row[j] for row, path in zip(inverse, basis) if path is not None),
                    Fraction(0)) for j in range(rounds)]
        if min(dual) < 0:
            # Previously displaced slacks must also be allowed to enter.
            j = dual.index(min(dual))
            direction = [row[j] for row in inverse]
            entering = None
        else:
            cost, entering = _cheapest(tail, dual)
            if cost >= 1:
                scale = sum(dual)
                mixture = tuple((sum(row) / scale, path) for row, path in zip(inverse, basis)
                                if path is not None and sum(row) > 0)
                prices = tuple(x / scale for x in dual)
                return Capacity(order, mixture, prices, 1 / (scale * tail[0]), used)
            column = _loads(tail, entering)
            direction = [sum(x * y for x, y in zip(row, column)) for row in inverse]
        if used == pivot_limit:
            raise RuntimeError("worker capacity pivot limit reached")
        basis[_pivot(inverse, direction)] = entering
