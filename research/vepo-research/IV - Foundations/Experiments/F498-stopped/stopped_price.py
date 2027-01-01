"""Off-policy pricing from total counts recorded by one known, deterministic rule."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from math import comb, isqrt

from forecast_plan import Decision
from panel_price import Interval, _extend, _number, _right_half


def _solve(matrix, rhs):
    """Exact elimination on a positive definite Gram matrix."""
    rows = [a + [b] for a, b in zip(matrix, rhs)]
    for i in range(len(rows)):
        pivot = rows[i][i]
        if pivot <= 0:
            raise ValueError("singular stopped experiment")
        rows[i] = [x / pivot for x in rows[i]]
        for j in range(len(rows)):
            if i != j and rows[j][i]:
                scale = rows[j][i]
                rows[j] = [x - scale * y for x, y in zip(rows[j], rows[i])]
    return [r[-1] for r in rows]


def _strata(rule):
    @cache
    def count(node, remaining):
        if not node.width and node.action in ("move", "stay"):
            return Counter({(0, 0): 1})
        w = node.width
        if node.action != "ask" or not 1 <= w <= remaining:
            raise ValueError("expected a valid rule using at most 16 replies")
        out = Counter()
        for j in range(w + 1):
            for (n, k), paths in count(node.after(j), remaining - w).items():
                out[n + w, k + j] += comb(w, j) * paths
        return out

    return count(rule, 16)


@dataclass(frozen=True, slots=True)
class StoppedPrice:
    labeled: bool
    scores: tuple
    residual: Interval
    domain: Interval

    def bound(self, histogram: dict) -> Interval:
        """Apply a simultaneous empirical CDF band in lexicographic stratum order."""
        for key, value in histogram.items():
            if (type(key) is not tuple or len(key) != 2 or any(type(i) is not int for i in key)
                    or type(value) is not int or value < 0):
                raise ValueError("invalid histogram entry")
        tasks = sum(histogram.values())
        if not tasks or not set(histogram).issubset(dict(self.scores)):
            raise ValueError("empty histogram or unreachable record")
        estimate = sum(histogram.get(k, 0) * s for k, s in self.scores) / tasks
        values = [s for _, s in self.scores]
        variation = sum(abs(a - b) for a, b in zip(values, values[1:]))
        slack = variation * F(isqrt(2 * tasks - 1) + 1, tasks)
        low = max(self.domain.lower, estimate + self.residual.lower - slack)
        high = min(self.domain.upper, estimate + self.residual.upper + slack)
        if low > high:
            raise ValueError("inconsistent data, model or confidence band")
        return Interval(low, high)


def stopped_price(logger: Decision, curve, *, labeled: bool) -> StoppedPrice:
    """Compile a target cost table for stopped logs collected under equal truth priors."""
    if type(labeled) is not bool:
        raise TypeError("specify whether truth labels are available")
    paths = _strata(logger)
    h = max(n for n, _ in paths)
    costs = tuple(map(_number, curve))
    if not 1 <= len(costs) <= h + 1:
        raise ValueError("target must fit the logger's longest path")
    costs = _extend(costs, h)
    domain = _right_half(costs)
    keys = set(paths)
    if labeled:
        keys.update((n, n - k) for n, k in paths)
    keys = sorted(keys)

    def column(n, k):
        # The two worlds can have different numbers of paths to a given record.
        def weight(i, correct):
            extra = i - correct
            if 0 <= extra <= h - n:
                return F(comb(h - n, extra), 2 * comb(h, i))
            return F(0)

        if labeled:
            multiplicity = paths[n, k] + paths[n, n - k]
            return [multiplicity * weight(i, k) for i in range(h + 1)]
        return [paths[n, k] * (weight(i, k) + weight(i, n - k)) for i in range(h + 1)]

    columns = [column(*key) for key in keys]
    fair = [
        sum(comb(h, i) * x for i, x in enumerate(col)) / 2**h for col in columns
    ]
    target = costs if labeled else tuple((x + y) / 2 for x, y in zip(costs, reversed(costs)))
    size = h + 1 if labeled else h // 2 + 1
    gram = [
        [sum(col[i] * col[j] / prob for col, prob in zip(columns, fair))
         for j in range(size)]
        for i in range(size)
    ]
    dual = _solve(gram, target[:size])
    scores = tuple(
        (key, sum(x * y for x, y in zip(col, dual)) / prob)
        for key, col, prob in zip(keys, columns, fair)
    )
    residual = _right_half(tuple(x - y for x, y in zip(costs, target)))
    return StoppedPrice(labeled, scores, Interval(min(residual), max(residual)),
                        Interval(min(domain), max(domain)))
