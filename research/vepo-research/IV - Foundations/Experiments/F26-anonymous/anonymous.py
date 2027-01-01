"""Exact small-team allocation for anonymous iid investigation waves."""
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from math import comb, expm1, fsum, isfinite, log, log1p


@dataclass
class Plan:
    tasks: int
    agents: int
    waves: int
    ratio: Fraction
    decisions: dict

    def simulate(self, rng):
        """Sample task indices per wave, retaining duplicates."""
        pending = set(range(self.tasks))
        agents = self.agents
        history = []
        for w in reversed(range(1, self.waves + 1)):
            if not agents or not pending:
                break
            ids = sorted(pending)
            n = self.decisions[len(ids), agents, w]
            draws = tuple(ids[rng.randrange(len(ids))] for _ in range(n))
            pending.difference_update(draws)
            agents -= n
            history.append(draws)
        return tuple(history)


def plan(tasks, rank, agents, waves, *, charge=lambda: None):
    """Optimize the fraction of rank-subsets completed. Small instances only."""
    if (any(type(v) is not int for v in (tasks, rank, agents, waves))
            or not 1 <= rank <= tasks or agents < 0 or waves < 1):
        raise ValueError("expected 1 <= rank <= tasks, agents >= 0, waves >= 1")
    waves = min(waves, max(1, agents))
    decisions = {}
    denominator = comb(tasks, rank)

    @cache
    def counts(u, n):
        charge()
        if not n:
            return (1,)
        old = counts(u, n-1)
        row = [0] * (min(u, n)+1)
        for j, v in enumerate(old):
            charge()
            row[j] += j * v
            if j < u:
                row[j+1] += (u-j) * v
        return tuple(row)

    @cache
    def solve(u, remaining, w):
        charge()
        if not u or not remaining or not w:
            return Fraction(comb(tasks-u, rank), denominator)
        best = Fraction(-1)
        for n in ([remaining] if w == 1 else range(1, remaining+1)):
            value = Fraction()
            for j, count in enumerate(counts(u, n)):
                charge()
                if count:
                    value += count * solve(u-j, remaining-n, w-1)
            value /= u**n
            if value > best:
                best = value
                decisions[u, remaining, w] = n
        return best

    value = solve(tasks, agents, waves)
    return Plan(tasks, agents, waves, value, decisions)


def target_loads(rank, waves, probability):
    """Asymptotic agents per pending task by wave and total per original task."""
    if (type(rank) is not int or rank < 1 or type(waves) is not int or waves < 1
            or not isfinite(probability) or not 0 < probability < 1):
        raise ValueError("invalid rank, waves or probability")
    length = log(rank) - log(-log(probability))
    if length <= 0:
        raise ValueError("asymptotic window does not reach this low target")

    def loads(last):
        values = [last]
        for _ in range(waves-1):
            values.append(log1p(values[-1]))
        return tuple(reversed(values))

    lo, hi = 0.0, length
    for _ in range(64):
        mid = (lo+hi)/2
        if fsum(loads(mid)) < length:
            lo = mid
        else:
            hi = mid
    x = loads((lo+hi)/2)
    return x, x[0] - expm1(-fsum(x[:-1]))
