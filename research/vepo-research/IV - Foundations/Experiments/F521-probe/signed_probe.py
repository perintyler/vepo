"""Sample a centered quadratic agreement score on immutable trial labels."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, comb
import re
from secrets import randbelow

from portfolio import full_id
from provenance import Trial
from visibility import syntax


@dataclass(frozen=True)
class Budget:
    axes: int
    draws: int
    population_bias: Fraction
    second_moment: Fraction


@dataclass(frozen=True)
class Receipt:
    budget: Budget
    selection: tuple[int, ...]
    labels: tuple[tuple[int, bool], ...]
    score: Fraction


def _amplitude(axes):
    return Fraction(4**axes, 1 + 3**axes)


def budget(axes: int) -> Budget:
    """First choose a base-eight dimension. No trial enumeration needed."""
    if type(axes) is not int or axes < 1:
        raise ValueError("need at least one axis")
    w = _amplitude(axes)
    s = ceil(2*w) + 1
    return Budget(axes, s, Fraction(1, 1 + 3**axes),
                  1 + Fraction(4, s) + w*w / comb(s, 2))


def _kernel(i, j, axes):
    difference = i ^ j
    parity = 1
    for _ in range(axes):
        if difference & 7 == 0:
            parity = -parity
        difference >>= 3
    return parity


def score(axes, selection, labels):
    """Recompute from ordered draws and a dictionary of distinct Boolean labels."""
    if type(axes) is not int or axes < 1:
        raise ValueError("invalid axes")
    if (type(selection) is not tuple or len(selection) < 2
            or any(type(i) is not int or i < 0 or i.bit_length() > 3*axes
                   for i in selection)):
        raise ValueError("invalid draw list")
    counts = Counter(selection)
    if (type(labels) is not dict or labels.keys() != counts.keys()
            or any(type(i) is not int or type(y) is not bool for i, y in labels.items())):
        raise ValueError("one Boolean label per distinct index required")

    # Different positions can refer to the same trial. Keep the diagonal.
    value = (-1)**axes * sum(comb(c, 2) for c in counts.values())
    indices = list(counts)
    for a, i in enumerate(indices):
        for b in range(a):
            j = indices[b]
            sign = 1 if labels[i] == labels[j] else -1
            value += sign * counts[i] * counts[j] * _kernel(i, j, axes)
    return _amplitude(axes) * value / comb(len(selection), 2)


def audit(trials: tuple[Trial, ...]) -> Budget:
    """Row-major order. Check every declared source projection before sampling."""
    if type(trials) is not tuple or not trials:
        raise ValueError("supply an ordered tuple of trials")
    axes = (len(trials).bit_length() - 1) // 3
    if axes < 1 or 8**axes != len(trials):
        raise ValueError("need a positive power of eight trials")
    masks = {}
    seen = set()
    for i, job in enumerate(trials):
        if (type(job) is not Trial or type(job.delta) is not str or not full_id(job.delta)
                or type(job.path) is not str
                or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", job.path)
                or any(part in ("", ".", "..") for part in job.path.split("/"))
                or (job.delta, job.path) in seen):
            raise ValueError("need distinct immutable Python targets")
        seen.add((job.delta, job.path))
        if (type(job.sources) is not tuple or not job.sources
                or any(type(z) is not str or not z for z in job.sources)
                or len(set(job.sources)) != len(job.sources)):
            raise ValueError("declare distinct source names for each trial")
        for source in job.sources:
            row = masks.setdefault(source, [0] * axes)
            for j in range(axes):
                row[j] |= 1 << ((i >> (3*j)) & 7)
                if row[j].bit_count() > 4:
                    raise ValueError("a source spans more than four symbols on an axis")
    return budget(axes)


def sample(trials, *, draw=randbelow, inspect=syntax) -> Receipt:
    """Freeze all tickets before buying unique labels, grouped by saved revision."""
    plan = audit(trials)
    sel = tuple(draw(len(trials)) for _ in range(plan.draws))
    if any(type(i) is not int or not 0 <= i < len(trials) for i in sel):
        raise ValueError("invalid ticket")
    batches = {}
    for i in dict.fromkeys(sel):
        job = trials[i]
        batches.setdefault(job.delta, {})[job.path] = i
    labels = {}
    for delta, jobs in batches.items():
        got = inspect(delta, tuple(jobs))
        if (type(got) is not dict or got.keys() != jobs.keys()
                or any(type(k) is not str or type(v) is not bool for k, v in got.items())):
            raise ValueError("expected exact named Boolean labels")
        labels.update((i, got[path]) for path, i in jobs.items())
    return Receipt(plan, sel, tuple(sorted(labels.items())), score(plan.axes, sel, labels))
