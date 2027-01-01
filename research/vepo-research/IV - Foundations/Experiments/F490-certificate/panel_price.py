"""Bound the cost of a fixed forecast rule using independent calibration panels."""

from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from math import comb, isqrt

from forecast_plan import Decision


def _number(value):
    if type(value) not in (int, F):
        raise TypeError("expected integer or Fraction")
    return F(value)


def _extend(row, degree):
    """Pad a rule with ignored votes, conditional on total correct replies."""
    while len(row) <= degree:
        n = len(row)
        row = (row[0],) + tuple(
            (k * row[k - 1] + (n - k) * row[k]) / n for k in range(1, n)
        ) + (row[-1],)
    return row


def cost_curve(rule: Decision, prior, false_move, missed_move, *, worker=1, setup=0):
    """Return costs indexed by number correct on a padded execution of the rule."""
    p, fp, fn, unit, fee = map(_number, (prior, false_move, missed_move, worker, setup))
    if not 0 <= p <= 1 or min(fp, fn, unit, fee) < 0:
        raise ValueError("invalid prior or costs")

    @cache
    def depth(node, available=64):
        if node.action in ("move", "stay") and not node.width:
            return 0
        if node.action != "ask" or not node.width:
            raise ValueError("invalid rule")
        if node.width > available:
            raise ValueError("offline limit of 64 replies")
        return node.width + max(
            depth(node.after(i), available - node.width) for i in range(node.width + 1)
        )

    depth(rule)

    @cache
    def row(node, truth):
        n, w = depth(node), node.width
        if not w:
            return (fn if truth and node.action == "stay"
                    else fp if not truth and node.action == "move" else F(0),)
        # First-batch hits have a hypergeometric law given total hits.
        suffix = [
            _extend(row(node.after(j if truth else w - j), truth), n - w)
            for j in range(w + 1)
        ]
        return tuple(
            fee + unit * w + sum(
                comb(w, j) * comb(n - w, k - j) * suffix[j][k - j]
                for j in range(max(0, k - (n - w)), min(k, w) + 1)
            ) / comb(n, k)
            for k in range(n + 1)
        )

    return tuple(p * a + (1 - p) * b for a, b in zip(row(rule, True), row(rule, False)))


def _right_half(row):
    """Bernstein coefficients after restricting accuracy to [1/2, 1]."""
    edge = [row[-1]]
    while len(row) > 1:
        row = tuple((a + b) / 2 for a, b in zip(row, row[1:]))
        edge.append(row[-1])
    return tuple(reversed(edge))


@dataclass(frozen=True, slots=True)
class Interval:
    lower: F
    upper: F

    def compare(self, baseline):
        price = _number(baseline)
        if self.upper < price:
            return "buy"
        if self.lower > price:
            return "decline"
        return "uncertain"


def certify(curve, histogram, *, labeled: bool, scores=()) -> Interval:
    """Simultaneous 95% bounds. Histogram index is correct count, or yes count without labels."""
    target = tuple(map(_number, curve))
    hist = tuple(histogram)
    m = len(hist) - 1
    if not 1 <= len(target) <= 65 or not 1 <= m <= 64 or type(labeled) is not bool:
        raise ValueError("invalid dimensions or label flag")
    if any(type(v) is not int or v < 0 for v in hist) or not sum(hist):
        raise ValueError("expected nonnegative counts and at least one panel")
    n = sum(hist)
    radius = F(isqrt(2 * n - 1) + 1, n)
    degree = max(m, len(target) - 1)
    target = _extend(target, degree)
    domain = _right_half(target)
    low, high = min(domain), max(domain)

    def candidates():
        if degree == m:
            yield target
        yield from scores

    for score in candidates():
        table = tuple(map(_number, score))
        if len(table) != m + 1:
            raise ValueError("score length must match the histogram")
        if not labeled:
            table = tuple((a + b) / 2 for a, b in zip(table, reversed(table)))
        observed = sum(h * v for h, v in zip(hist, table)) / n
        slack = radius * sum(abs(a - b) for a, b in zip(table, table[1:]))
        residual = _right_half(tuple(a - b for a, b in zip(target, _extend(table, degree))))
        low = max(low, observed - slack + min(residual))
        high = min(high, observed + slack + max(residual))
    if low > high:
        raise ValueError("inconsistent bounds, check model and calibration panels")
    return Interval(low, high)
