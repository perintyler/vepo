"""Inspect saved trials with a declared map of shared random inputs."""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd
import re
from secrets import randbelow

from portfolio import full_id
from visibility import syntax


@dataclass(frozen=True)
class Trial:
    delta: str
    path: str
    sources: tuple[str, ...]


@dataclass(frozen=True)
class Plan:
    tickets: tuple[int, ...]
    load: int
    randomized: bool
    miss: Fraction


@dataclass(frozen=True)
class Result:
    design: Plan
    selection: tuple[int, ...]
    observations: tuple[tuple[Trial, bool], ...]
    witness: Trial | None


def _validate(trials, budget, p):
    if (type(trials) is not tuple or not 1 <= len(trials) <= 64
            or type(budget) is not int or not 1 <= budget <= len(trials)
            or type(p) is not Fraction or not 0 < p < 1 or p.denominator.bit_length() > 48):
        raise ValueError("expected a bounded panel, read budget and exact forecast")
    seen = set()
    size = 0
    for job in trials:
        if (type(job) is not Trial or type(job.delta) is not str or not full_id(job.delta)
                or type(job.path) is not str
                or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", job.path)
                or any(part in ("", ".", "..") for part in job.path.split("/"))
                or (job.delta, job.path) in seen):
            raise ValueError("need distinct saved targets with literal Python paths")
        seen.add((job.delta, job.path))
        if (type(job.sources) is not tuple or not 1 <= len(job.sources) <= 256
                or any(type(s) is not str or not s for s in job.sources)
                or len(set(job.sources)) != len(job.sources)):
            raise ValueError("list distinct independent source names for each trial")
        size += len(job.sources)
    if size > 256:
        raise ValueError("at most 256 source incidences")


def _round_up(value, degree):
    # Bound the nonnegative degree-th root, capped at one.
    scale = 1 << 48
    lo, hi = 0, scale
    target = value.numerator * scale**degree
    while lo < hi:
        mid = (lo + hi) // 2
        if mid**degree * value.denominator >= target:
            hi = mid
        else:
            lo = mid + 1
    return Fraction(lo, scale)


def _random_bound(total, load, budget, p):
    # For J tickets carrying flags, (1-J/total)**budget <= C(r)*r**J.
    # Search a grid by the sign of the log derivative. At a tie use the
    # smallest maximizing J (right derivative). Only the bound needs to be exact.
    scale = 256

    def evaluate(i):
        r = Fraction(i, scale)
        terms = [Fraction((total-j)**budget, total**budget) / r**j
                 for j in range(total)]
        j = max(range(total), key=terms.__getitem__)
        moment = 1 - p + p * r**load
        return total * p * r**load >= j * moment, terms[j], moment

    lo, hi = 1, scale
    while lo < hi:
        mid = (lo + hi) // 2
        if evaluate(mid)[0]:
            hi = mid
        else:
            lo = mid + 1
    best = 1 - p
    for i in {lo, max(1, lo - 1)}:
        _, c, moment = evaluate(i)
        best = min(best, _round_up(c**load * moment**total, load))
    if budget == 2:
        best = min(best, (1 - p)**2 + p * (1 - p) * load / total)
    return best


def certify(trials, budget, p, tickets, *, randomized):
    """Compute a bound from scratch for any supported ticket assignment."""
    _validate(trials, budget, p)
    if (type(randomized) is not bool or type(tickets) is not tuple
            or len(tickets) != len(trials)
            or any(type(a) is not int or not 0 <= a <= 128 for a in tickets)
            or not 1 <= sum(tickets) <= 128
            or (not randomized and sum(a > 0 for a in tickets) > budget)):
        raise ValueError("invalid tickets or over-budget deterministic support")
    loads = {}
    for job, count in zip(trials, tickets):
        for name in job.sources:
            loads[name] = loads.get(name, 0) + count
    total, load = sum(tickets), max(loads.values())
    if randomized:
        bound = _random_bound(total, load, budget, p)
    else:
        bound = min(1 - p, _round_up((1 - p)**total, load))
    return Plan(tickets, load, randomized, bound)


def plan(trials, budget, p):
    """Compare fixed and private schedules along a multiplicative weights path."""
    _validate(trials, budget, p)
    counts = [0] * len(trials)
    loads = {s: 0 for job in trials for s in job.sources}
    prices = [5**i * 4**(128-i) for i in range(129)]
    fixed = private = None
    for total in range(1, 129):
        i = min(range(len(trials)), key=lambda j:
                sum(prices[loads[s]] for s in trials[j].sources))
        counts[i] += 1
        for s in trials[i].sources:
            loads[s] += 1
        ratio = Fraction(total, max(loads.values()))
        if private is None or ratio > private[0]:
            private = (ratio, tuple(counts))
        if (sum(a > 0 for a in counts) <= budget
                and (fixed is None or ratio > fixed[0])):
            fixed = (ratio, tuple(counts))
    choices = []
    for (_, tickets), randomized in [(fixed, False), (private, True)]:
        factor = gcd(*tickets)
        allocation = tuple(a // factor for a in tickets)
        choices.append(certify(trials, budget, p, allocation, randomized=randomized))
    return min(choices, key=lambda choice: choice.miss)


def run(trials, budget, p, *, inspect=syntax, draw=randbelow):
    """Freeze the entire selection before dispatch. True means a named fault."""
    design = plan(trials, budget, p)
    pool = tuple(i for i, a in enumerate(design.tickets) for _ in range(a))
    if design.randomized:
        chosen = []
        for _ in range(budget):
            rank = draw(len(pool))
            if type(rank) is not int or not 0 <= rank < len(pool):
                raise ValueError("bad ticket draw")
            chosen.append(pool[rank])
    else:
        chosen = list(dict.fromkeys(pool))
    observed = []
    witness = None
    for i in dict.fromkeys(chosen):
        trial = trials[i]
        labels = inspect(trial.delta, (trial.path,))
        if (type(labels) is not dict or set(labels) != {trial.path}
                or type(labels[trial.path]) is not bool):
            raise ValueError("invalid named result")
        fault = labels[trial.path]
        observed.append((trial, fault))
        if fault:
            witness = trial
            break
    return Result(design, tuple(chosen), tuple(observed), witness)
