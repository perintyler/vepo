"""Exact noisy decision tests for disjoint binary posterior splits. See SPLIT_TESTS.md."""

from dataclasses import dataclass
from fractions import Fraction
from math import ceil


def _rational(x):
    if type(x) not in (int, Fraction):
        raise ValueError("expected an integer or Fraction")
    return Fraction(x)


def _budget(radius, noise):
    h, delta = _rational(radius), _rational(noise)
    if not 0 < h <= Fraction(1, 2) or delta <= 0:
        raise ValueError("expected radius in (0,1/2] and positive noise")
    # The error interval is closed. Digits need strictly more than 2*delta.
    return ceil(h / (4 * delta)) - 1


def _choose(n, k, cap):
    """Binomial coefficient saturated at cap, including for huge layer indices."""
    if k > n:
        return 0
    k = min(k, n - k)
    value = 1
    for i in range(1, k + 1):
        value = value * (n - k + i) // i
        if value >= cap:
            return cap
    return value


def _extend(q, budget, copies, limit):
    if not q or not budget or copies == limit:
        return copies
    # Every full layer has equal coordinate totals. Search its last degree.
    lo, hi = 0, budget + 1
    cap = budget // copies + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _choose(q + mid, q + 1, cap) < cap:
            lo = mid
        else:
            hi = mid
    full = copies * _choose(q + lo, q, limit)
    left = budget - copies * _choose(q + lo, q + 1, cap)
    return min(limit, full + q * left // (lo + 1))


def split_capacity(workers, radius, noise):
    """Maximum distinguishable catalog size for round widths in execution order.

    Each worker uses one arbitrary finite menu. The result includes the geometric
    limit on disjoint intervals of the requested radius in [0,1].
    """
    budget = _budget(radius, noise)
    if type(workers) is not tuple or any(type(q) is not int or q < 0 for q in workers):
        raise ValueError("expected a tuple of nonnegative integer round widths")
    limit = 1 // (2 * Fraction(radius))
    count = 1
    for q in reversed(workers):
        count = _extend(q, budget, count, limit)
    return count


@dataclass(frozen=True)
class SplitTest:
    prior_one: Fraction
    actions: tuple[tuple[Fraction, Fraction], ...]
    spacing: Fraction
    noise: Fraction
    digits: tuple[int, ...]

    def decode(self, score):
        """Decode a noisy signed gap. Reject scores outside all assigned intervals."""
        score = _rational(score)
        digit = round(score / self.spacing)
        if digit not in self.digits or abs(score - self.spacing * digit) > self.noise:
            raise ValueError("score outside the assigned noise intervals")
        return digit


def make_split_test(centers, digits, radius, noise):
    """Build the prior and menu for one worker's digit assignment."""
    budget = _budget(radius, noise)
    h, delta = Fraction(radius), Fraction(noise)
    if type(centers) is not tuple or not centers:
        raise ValueError("expected a nonempty tuple of centers")
    centers = tuple(map(_rational, centers))
    if (centers[0] < h or centers[-1] > 1 - h
            or any(b - a < 2 * h for a, b in zip(centers, centers[1:]))):
        raise ValueError("expected ordered disjoint split interiors in [0,1]")
    if (type(digits) is not tuple or len(digits) != len(centers)
            or any(type(z) is not int or z < 0 for z in digits)
            or sum(digits) > budget):
        raise ValueError("expected one nonnegative integer per center within total budget")
    if not any(digits):
        return SplitTest(Fraction(1, 2), ((Fraction(0), Fraction(0)),),
                         3 * delta, delta, digits)

    spacing = delta + h / (4 * budget)
    # Give each desired hinge its slope jump, then fit the affine pieces
    # inside a common payoff box by choosing the query prior.
    hinges = [(t, 4 * spacing * z / h) for t, z in zip(centers, digits) if z]
    left = sum(t * w for t, w in hinges)
    right = sum((1 - t) * w for t, w in hinges)
    p = (right + 2 - left) / 4
    actions = [(left / (2 * (1 - p)), Fraction(0))]
    gain = Fraction(0)
    for t, w in hinges:
        left -= t * w
        gain += (1 - t) * w
        actions.append((left / (2 * (1 - p)), gain / (2 * p)))
    return SplitTest(p, tuple(actions), spacing, delta, digits)
