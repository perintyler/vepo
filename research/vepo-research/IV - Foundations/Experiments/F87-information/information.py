"""Exact job selection for small deterministic hypothesis tables. See INFORMATION.md."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import log, log1p, log2, prod


@dataclass(frozen=True)
class Plan:
    states: tuple[int, ...]
    mass: int
    prior: Fraction
    residual: Fraction
    work: int
    batch: tuple[str, ...] = ()
    branches: tuple[tuple[tuple[int, ...], "Plan"], ...] = ()

    @property
    def expected_jobs(self):
        return Fraction(self.work, self.mass)

    @property
    def information_bits(self):
        gain = self.prior / self.residual
        if gain < 2:
            return log1p(float(gain - 1)) / (self.mass * log(2))
        return (log2(gain.numerator) - log2(gain.denominator)) / self.mass

    def follow(self, replies):
        """Consume one joint reply in batch order, rejecting unsupported outcomes."""
        key = tuple(replies)
        if self.batch and all(type(x) is int for x in key):
            for answer, child in self.branches:
                if answer == key:
                    return child
        raise ValueError("no matching observation in the current hypothesis table")


def _partition(states, batch, table):
    groups = {}
    for i in states:
        key = tuple(table[name][i] for name in batch)
        groups.setdefault(key, []).append(i)
    return groups


def optimize(weights, jobs, *, budget, waves, target=None):
    """Maximize information, breaking ties by expected total job count."""
    if any(type(n) is not int or n < 0 for n in (budget, waves)):
        raise ValueError("expected nonnegative integer limits")
    weights = tuple(weights)
    if not weights or any(type(w) is not int or w <= 0 for w in weights):
        raise ValueError("expected positive integer weights")
    if sum(weights) > 4096:
        raise ValueError("total weight exceeds 4096")
    states = tuple(range(len(weights)))

    def column(values):
        result = tuple(values)
        if len(result) != len(states) or any(type(v) is not int or v < 0 for v in result):
            raise ValueError("expected one nonnegative integer per hypothesis")
        return result

    if len(jobs) > 24:
        raise ValueError("at most 24 jobs")
    labels = states if target is None else column(target)
    if any(type(name) is not str or not name for name in jobs):
        raise ValueError("job names must be nonempty strings")
    table = {name: column(jobs[name]) for name in sorted(jobs)}

    remaining = 100_000

    @cache
    def visit(active, slots, rounds):
        nonlocal remaining
        counts = Counter()
        for i in active:
            counts[labels[i]] += weights[i]
        mass = sum(counts.values())
        prior = Fraction(mass**mass, prod(c**c for c in counts.values()))
        best = Plan(active, mass, prior, prior, 0)
        if not slots or not rounds or prior == 1:
            return best
        live = [name for name, values in table.items()
                if any(values[i] != values[active[0]] for i in active)]
        for size in range(1, min(slots, len(live)) + 1):
            for batch in combinations(live, size):
                if not remaining:
                    raise RuntimeError("more than 100000 candidate batches")
                remaining -= 1
                groups = _partition(active, batch, table)
                branches = tuple(
                    (key, visit(tuple(group), slots - size, rounds - 1))
                    for key, group in sorted(groups.items())
                )
                residual = prod(child.residual for _, child in branches)
                work = size * mass + sum(child.work for _, child in branches)
                if (residual, work) < (best.residual, best.work):
                    best = Plan(active, mass, prior, residual, work, batch, branches)
        return best

    return visit(states, min(budget, len(table)), min(waves, budget, len(table)))
