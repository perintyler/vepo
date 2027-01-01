"""Exact named checks for small panels with unrestricted batches. See AUDIT.md."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from functools import cache
from math import comb
from secrets import randbelow
from types import MappingProxyType


@dataclass(frozen=True)
class Result:
    faults: frozenset[str]
    unchecked: frozenset[str]
    batches: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class Audit:
    paths: tuple[str, ...]
    r: int
    calls: int
    early_probability: Fraction
    worst_error: Fraction
    mean_submissions: Fraction
    _sizes: Mapping[tuple[int, int, int], int] = field(repr=False, compare=False)

    def run(self, inspect, *, draw=randbelow):
        """Use fresh independent draws. A callback returns one bool per requested path."""
        def choose(limit):
            result = draw(limit)
            if type(result) is not int or not 0 <= result < limit:
                raise ValueError("invalid random draw")
            return result

        p = self.early_probability
        early = p == 1 or (p > 0 and choose(p.denominator) < p.numerator)
        order = list(self.paths)
        if early and self.r:
            for i in range(len(order) - 1, 0, -1):
                j = choose(i + 1)
                order[i], order[j] = order[j], order[i]

        faults = set()
        batches = []
        start = 0
        while start < len(order):
            left = len(order) - start
            need = self.r - len(faults)
            remaining = self.calls - len(batches)
            if early and need == 0:
                break
            if early and 0 < need < left and remaining > 1:
                size = self._sizes[left, need, remaining]
            else:
                size = left
            batch = tuple(order[start:start + size])
            reply = inspect(batch)
            if type(reply) is not dict or any(type(k) is not str for k in reply):
                raise ValueError("expected a dictionary keyed by path")
            if reply.keys() != set(batch) or any(type(v) is not bool for v in reply.values()):
                raise ValueError("expected one Boolean per requested path")
            faults.update(k for k, v in reply.items() if v)
            batches.append(batch)
            start += size
        return Result(frozenset(faults), frozenset(order[start:]), tuple(batches))


def plan(paths, *, r, calls, error=0):
    """Minimize mean submissions at exactly r faults. Every count up to r is exact."""
    if isinstance(paths, (str, bytes)):
        raise ValueError("expected a sequence of paths")
    paths = tuple(paths)
    n = len(paths)
    if not 1 <= n <= 64 or any(type(p) is not str or not p for p in paths):
        raise ValueError("expected 1 to 64 nonempty path names")
    if len(set(paths)) != n:
        raise ValueError("duplicate path")
    if type(r) is not int or not 0 <= r < n or type(calls) is not int or calls < 1:
        raise ValueError("require 0 <= r < n and at least one call")
    if type(error) not in (int, Fraction) or not 0 <= error <= 1:
        raise ValueError("error must be an integer or Fraction between zero and one")

    sizes = {}
    remaining = 100_000

    @cache
    def best(left, need, rounds):
        # Count (need + 1)-sets isolated before the last call.
        nonlocal remaining
        if need == 0:
            return left
        if left <= need or rounds == 1:
            return 0
        maximum = 0
        for size in range(1, left):
            score = 0
            for hits in range(max(0, size + need + 1 - left), min(size, need) + 1):
                if remaining == 0:
                    raise ValueError("audit search exceeds 100000 transitions")
                remaining -= 1
                score += comb(size, hits) * best(left - size, need - hits, rounds - 1)
            # Largest maximizer is essential for the all-count guarantee.
            if score >= maximum:
                maximum = score
                sizes[left, need, rounds] = size
        return maximum

    calls = min(calls, n)
    count = best(n, r, calls) if error else 0
    peak = Fraction(count, comb(n, r + 1))
    risk = min(Fraction(error), peak)
    early = risk / peak if peak else Fraction(0)
    mean = n - early * Fraction(count, comb(n, r))
    return Audit(paths, r, calls, early, risk, mean, MappingProxyType(sizes))
