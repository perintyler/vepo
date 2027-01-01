"""Select equality probes for private concatenations with public lengths."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from secrets import randbelow

_PRIME = (1 << 521) - 1


@dataclass(frozen=True)
class Comparison:
    settings: tuple
    failure_bound: Fraction
    point: int | None


def _inspect(plan, names, columns):
    base = 0
    slope = Counter()
    for stage in plan:
        if len(stage) not in (1, 3):
            raise ValueError('invalid stage')
        for d in (stage if len(stage) == 1 else stage[1:]):
            if type(d) is not int or d < 0:
                raise ValueError('expected nonnegative integer length')
        if len(stage) == 1:
            base += stage[0]
        else:
            i, lo, hi = stage
            names.setdefault(i, len(names))
            # Conditioning on i=1 absorbs its own prefix shift.
            key = (i, frozenset((j, d) for j, d in slope.items() if d and i != j))
            columns.setdefault(key, None)
            base += lo
            slope[i] += hi - lo
    return base, slope


def _independent(row, pivots, modulus, work):
    # Keep independent input rows. Reduced vectors are elimination aids only.
    for k in range(len(row)):
        value = row[k]
        if not value:
            continue
        if k not in pivots:
            pivots[k] = row
            return True
        pivot = pivots[k]
        work['cells'] += len(row)
        row = [a * pivot[k] - b * value for a, b in zip(row, pivot)]
        if modulus:
            row = [a % modulus for a in row]
        else:
            factor = gcd(*row)
            if not factor:
                return False
            row = [a // factor for a in row]
    return False


def _span(names, columns, point, work):
    p = _PRIME if point is not None else None
    basis = [(frozenset(), [1] * (len(columns) + 1))]
    vectors = [(i, dict(d)) for i, d in columns]
    for j in names:
        pivots = {}
        kept = []
        for bit in (0, 1):
            weights = [1]
            for i, delta in vectors:
                d = max(0, delta.get(j, 0) * (1 if bit else -1))
                if i == j and not bit:
                    weights.append(0)
                else:
                    weights.append(pow(point, d, p) if p else 1 << d)
            for s, v in basis:
                row = [a * b for a, b in zip(v, weights)]
                if p:
                    row = [a % p for a in row]
                work['candidates'] += 1
                if _independent(row, pivots, p, work):
                    kept.append((s | {j} if bit else s, row))
        basis = kept
    return tuple(s for s, _ in basis)


def flat_suite(first, second, *, randomize=False, max_shift=8192, work=None):
    """Compare schemas of (length,) and (name, len0, len1) stages.

    Exact by default. In randomized mode commit shapes before this call,
    retain the returned error bound, and never screen draws for short suites.
    See FLAT.md for the precise guarantee and resource limitations.
    """
    if work is None:
        work = Counter()
    columns = {}
    names = {}
    a, left = _inspect(first, names, columns)
    b, right = _inspect(second, names, columns)
    if a != b:
        return Comparison((frozenset(),), Fraction(), None)
    for i in names:
        if left[i] != right[i]:
            return Comparison((frozenset([i]),), Fraction(), None)
    unit = gcd(*(d for _, terms in columns for _, d in terms)) or 1
    if unit > 1:
        columns = {(i, frozenset((j, d // unit) for j, d in terms)): None
                   for i, terms in columns}
    widths = [sum(abs(d) for _, d in terms) for _, terms in columns]
    work['columns'] += len(columns) + 1
    work['width_sum'] += sum(widths)
    work['max_width'] = max(work['max_width'], max(widths, default=0))
    if randomize:
        bound = Fraction(sum(widths), _PRIME)
        if bound >= 1:
            raise OverflowError('degree budget exceeds field')
        point = randbelow(_PRIME)
    else:
        if max(widths, default=0) > max_shift:
            raise OverflowError('prefix variation exceeds exact budget')
        bound = Fraction()
        point = None
    settings = _span(names, columns, point, work)
    if len(settings) == len(columns) + 1:
        bound = Fraction()  # Independently checkable full rank.
    return Comparison(settings, bound, point)
