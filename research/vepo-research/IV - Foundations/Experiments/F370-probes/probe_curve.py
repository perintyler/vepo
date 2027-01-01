"""Predict joint recovery under equality probes. See PROBE_CURVE.md."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate
from math import prod


@dataclass(frozen=True)
class Forecast:
    """Skip later tests on a hit. At a deadline guess each remaining leader."""

    order: tuple[tuple[int, int], ...]
    last: tuple[int, ...]
    success: tuple[Fraction, ...]
    upper: tuple[Fraction, ...]
    log_concave: bool


def _majorant(row):
    # Replace each adjacent ratio by the largest one at or to its right.
    ratios = []
    top = Fraction(0)
    for j in range(len(row) - 1, 0, -1):
        top = max(top, Fraction(row[j], row[j - 1]))
        ratios.append(top)
    return tuple(accumulate(reversed(ratios), lambda a, b: a * b, initial=row[0]))


def _multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        if a:
            for j, b in enumerate(right):
                if b:
                    result[i + j] += a * b
    return result


def _mass(rows):
    # Analyze the order under negative answers. A hit deletes only future
    # occurrences of its coordinate. Coefficients count actual probes spent.
    counts = [0] * len(rows)
    order = []
    gains = [prod(row[0] for row in rows)] + [0] * sum(len(row) - 1 for row in rows)
    factors = [[row[0]] for row in rows]
    while len(order) + 1 < len(gains):
        i = max(
            (j for j, t in enumerate(counts) if t + 1 < len(rows[j])),
            key=lambda j: Fraction(rows[j][counts[j] + 1], rows[j][counts[j]]),
        )
        t = counts[i]
        order.append((i, t))
        # Only the next leader becomes newly correct on this probe.
        mass = [rows[i][t + 1]]
        for j, factor in enumerate(factors):
            if i != j:
                mass = _multiply(mass, factor)
        for degree, weight in enumerate(mass, t + 1):
            gains[degree] += weight

        counts[i] += 1
        # Hits at tests 1..t+1, plus the new default after all misses.
        factors[i] = [0, *rows[i][:t + 1]]
        factors[i][-1] += rows[i][t + 1]
    return order, tuple(accumulate(gains))


def forecast(weights):
    """Return the probe order, its exact success and a bound for every budget.

    Pass a nonempty tuple of nonempty positive integer tuples. Candidate labels
    are original zero-based positions, even if the caller supplies unsorted rows.
    """
    if type(weights) is not tuple or not weights:
        raise ValueError("expected a nonempty tuple of candidate lists")
    if any(type(row) is not tuple or not row
           or any(type(w) is not int or w <= 0 for w in row) for row in weights):
        raise ValueError("expected nonempty tuples of positive integer weights")
    labels = [sorted(range(len(row)), key=lambda j: -row[j]) for row in weights]
    rows = tuple(tuple(row[j] for j in ids) for row, ids in zip(weights, labels))
    total = prod(map(sum, rows))
    ranked, mass = _mass(rows)
    order = tuple((i, labels[i][j]) for i, j in ranked)
    success = tuple(Fraction(x, total) for x in mass)
    envelope = tuple(map(_majorant, rows))
    exact = envelope == rows
    if exact:
        upper = success
    else:
        # The dominating log-concave problem has the same actions. Its optimal
        # unnormalized mass bounds every original strategy, including adaptive ones.
        _, bound = _mass(envelope)
        upper = tuple(Fraction(min(x, total), total) for x in bound)
    return Forecast(order, tuple(ids[-1] for ids in labels), success, upper, exact)
