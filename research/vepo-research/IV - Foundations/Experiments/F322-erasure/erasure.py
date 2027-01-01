"""Estimate ambiguity from rows missing one uniform bit. See ERASURE.md."""

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
from random import Random


@dataclass(frozen=True)
class Estimate:
    mean: Fraction
    second_moment: Fraction
    proposals: int
    evaluations: int


def _ramp(m, s, t):
    return min(s, max(0, 2*t - m))


def _current(m, s, t, low, high):
    # Signed current from the lighter endpoint to the heavier, scaled by 2s.
    return s*(low + high) - _ramp(m, s, t) - _ramp(m, s, t + 1)


def _step(m, s, bits, x, g, ticket):
    """Return a Fraction on absorption, or the next integer vertex."""
    t = x.bit_count()
    sign = 1 - 2*(t % 2)
    base = 2*s*(5*s + m)
    if ticket < base:
        value = g(x)
        a = _ramp(m, s, t)
        variation = (t*(a - _ramp(m, s, t - 1))
                     + (m - t)*(_ramp(m, s, t + 1) - a))
        q = 10*s*s + 2*(m - 2*t)*(s*value - a) - variation
        return Fraction(sign*2*s*value, q) if ticket < q else x

    index, offset = divmod(ticket - base, 3*s)
    bit = bits[index]
    y = x ^ bit
    value, other = g(x), g(y)
    if offset < s:
        return Fraction(sign*(2*value - 1)) if value != other else x
    if x & bit:
        incoming = _current(m, s, t - 1, other, value)
    else:
        incoming = -_current(m, s, t, value, other)
    return y if offset - s < incoming else x


def _sample(m, s, bits, x, erased, g, draw):
    def walk(v):
        while type(v) is int:
            v = _step(m, s, bits, v, g, draw())
        return v

    sign = 1 - 2*(x.bit_count() % 2)
    if not erased:
        return sign * 5*s * walk(x)
    # x is the lower of two completions of the logged row.
    y = x | erased
    low, high = g(x), g(y)
    base = Fraction(low + high, 2)
    current = _current(m, s, x.bit_count(), low, high)
    if current == 0:
        return base
    return base + Fraction(sign*current, 2*s) * walk(x if current > 0 else y)


def estimate(width, edges, rows, target, *, rng, limit=100000):
    """Estimate risk of omitting target, using (missing_index, observed_mask) rows."""
    if type(width) is not int or not 2 <= width <= 4096:
        raise ValueError("expected width in 2..4096")
    if type(target) is not int or not 0 <= target < width:
        raise ValueError("invalid target index")
    if (type(edges) is not tuple or len(edges) > 4096
            or any(type(e) is not int or not 0 <= e < 1 << width for e in edges)):
        raise ValueError("expected at most 4096 edge masks")
    if type(rows) is not tuple or not 1 <= len(rows) <= 16384:
        raise ValueError("expected 1..16384 erased rows")
    for row in rows:
        if (type(row) is not tuple or len(row) != 2
                or type(row[0]) is not int or not 0 <= row[0] < width
                or type(row[1]) is not int or not 0 <= row[1] < 1 << width
                or row[1] >> row[0] & 1):
            raise ValueError("invalid row or missing bit set")
    if not isinstance(rng, Random) or type(limit) is not int or not 1 <= limit <= 100000:
        raise ValueError("expected Random and proposal limit in 1..100000")

    m = width - 1
    s = isqrt(m - 1) + 1
    bit = 1 << target
    bits = tuple(1 << i for i in range(width) if i != target)
    proposals = evaluations = 0

    def draw():
        nonlocal proposals
        if proposals >= limit:
            raise ValueError("proposal limit exceeded")
        proposals += 1
        return rng.randrange(10*s*s + 5*s*m)

    def conflict(x):
        nonlocal evaluations
        evaluations += 1
        if evaluations * len(edges) > 4000000:
            raise ValueError("edge evaluation limit exceeded")
        return int(any(x & e == e for e in edges))

    def forced_on(x):
        return conflict(x | bit)

    total = squares = Fraction(0)
    if 0 not in edges and any(e & bit for e in edges):
        for j, mask in rows:
            x = mask & ~bit
            erased = 0 if j == target else 1 << j
            value = (_sample(m, s, bits, x, erased, forced_on, draw)
                     - _sample(m, s, bits, x, erased, conflict, draw))
            total += value
            squares += value*value
    return Estimate(total / len(rows), squares / len(rows), proposals, evaluations)
