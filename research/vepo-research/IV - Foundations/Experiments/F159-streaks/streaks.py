"""Schedule consecutive syntax-fault counts on a saved panel. See STREAKS.md."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
import re

from portfolio import full_id
from reads import Source
from visibility import syntax


@dataclass(frozen=True)
class Split:
    sources: tuple[Source, ...]
    deadline: int
    cuts: tuple[int, ...]  # Number of jobs preceding each new segment.


@dataclass(frozen=True)
class Result:
    split: Split | None
    probes: tuple[tuple[int, ...], ...]
    waves: tuple[tuple[int, ...], ...]
    streaks: tuple[int, ...]


def _number(x, low, high):
    if type(x) is not int or not low <= x <= high:
        raise ValueError(f"expected an integer in [{low}, {high}]")


def _validate(sources, deadline):
    if type(sources) is not tuple or not 1 <= len(sources) <= 16384:
        raise ValueError("expected an ordered tuple of 1 to 16384 sources")
    _number(deadline, 1, len(sources))
    for s in sources:
        if (type(s) is not Source or type(s.delta) is not str or not full_id(s.delta)
                or type(s.path) is not str or len(s.path) > 1024
                or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                or any(p in ("", ".", "..") for p in s.path.split("/"))):
            raise ValueError("expected saved IDs and literal Python paths")
    if len(set(sources)) != len(sources):
        raise ValueError("duplicate saved target")


def batches(deadline, rounds):
    """Price the repair wave at four times the deadline per unresolved window."""
    _number(deadline, 1, 16384)
    _number(rounds, 1, 32)
    price = Fraction(4 * deadline)
    sizes = []
    for _ in range(rounds - 1):
        a = price.numerator.bit_length() - price.denominator.bit_length()
        if 2**a > price:
            a -= 1
        sizes.append(a)
        price = a + price / 2**a
    return tuple(reversed(sizes))


def _cover(n, t, labels):
    # At a cut b the clean label must be that of job b-1.
    last = at = 0
    cuts = []
    while n - last > t:
        candidate = last
        while at < last + t:
            if labels.get(at) is False:
                candidate = at + 1
            at += 1
        if candidate == last:
            return None
        cuts.append(candidate)
        last = candidate
    return tuple(cuts)


def _fetch(sources, indices, labels, inspect):
    by_id = defaultdict(list)
    for i in indices:
        if i not in labels:
            by_id[sources[i].delta].append(i)
    for delta, todo in by_id.items():
        for start in range(0, len(todo), 64):
            group = todo[start:start + 64]
            paths = tuple(sources[i].path for i in group)
            response = inspect(delta, paths)
            if (type(response) is not dict or set(response) != set(paths)
                    or any(type(name) is not str or type(v) is not bool
                           for name, v in response.items())):
                raise ValueError("expected one Boolean per requested target")
            labels.update((i, response[sources[i].path]) for i in group)

def _acquire(sources, t, budget, rounds, labels, probes, inspect):
    n = len(sources)
    if n <= t:
        return ()
    if budget < (n - 1) // t:
        return None

    # Make room for at least one probe per window in the budget.
    spacing = max(t + 1 - isqrt(t), (n + budget) // (budget + 1))
    width = t + 1 - spacing
    ends = tuple(range(spacing, n, spacing))  # possible cut counts

    def ask(order):
        batch = []
        used = set(labels)
        for i in order:
            if len(used) == budget:
                break
            if i not in used:
                batch.append(i)
                used.add(i)
        if batch:
            probes.append(tuple(batch))
            _fetch(sources, batch, labels, inspect)
        return _cover(n, t, labels)

    active = list(range(len(ends)))
    offset = 0
    for size in batches(t, rounds):
        if offset >= width:
            break
        stop = min(offset + size, width)
        cuts = ask(ends[j] - 1 - d for d in range(offset, stop) for j in active)
        if cuts is not None or len(labels) == budget:
            return cuts
        active = [j for j in active if not any(
            labels.get(ends[j] - 1 - d) is False for d in range(offset, stop))]
        offset = stop

    def repair():
        # With only a single wave, visit one candidate per window first.
        for j in active:
            yield ends[j] - 1
        for j in active:
            left = ends[j-1] - width if j else 0
            right = ends[j+1] if j+1 < len(ends) else n-1
            yield from range(left, right)

    return ask(repair())


def _execute(sources, split, labels, probes, inspect):
    n = len(sources)
    cuts = split.cuts if split is not None else ()
    if any(labels.get(b-1) is not False for b in cuts):
        raise ValueError("unverified reset")
    waves = []
    for start, end in zip((0,) + cuts, cuts + (n,)):
        for offset, i in enumerate(range(start, end)):
            if offset == len(waves):
                waves.append([])
            waves[offset].append(i)
    if split is not None and len(waves) > split.deadline:
        raise ValueError("deadline mismatch")
    streaks = [0] * n
    for r, wave in enumerate(waves):
        _fetch(sources, wave, labels, inspect)
        for i in wave:
            if labels[i]:
                streaks[i] = 1 + (streaks[i-1] if r else 0)
    return Result(split, tuple(probes), tuple(map(tuple, waves)), tuple(streaks))


def run(sources, deadline, budget, rounds, *, inspect=syntax):
    """Probe, then count all streaks. A missing certificate selects serial execution."""
    _validate(sources, deadline)
    _number(budget, 0, len(sources) - 1)
    _number(rounds, 1, 32)
    labels = {}
    probes = []
    cuts = _acquire(sources, deadline, budget, rounds, labels, probes, inspect)
    split = None if cuts is None else Split(sources, deadline, cuts)
    return _execute(sources, split, labels, probes, inspect)


def replay(sources, deadline, split, *, inspect=syntax):
    """Independently verify the cuts before issuing any job waves."""
    _validate(sources, deadline)
    if type(split) is not Split:
        raise ValueError("missing split")
    _validate(split.sources, split.deadline)
    if (split.sources != sources or split.deadline != deadline
            or type(split.cuts) is not tuple or len(split.cuts) >= len(sources)):
        raise ValueError("invalid binding or cut list")
    last = 0
    for b in split.cuts:
        _number(b, last+1, min(last+deadline, len(sources)-1))
        last = b
    if len(sources) - last > deadline:
        raise ValueError("tail exceeds deadline")
    labels = {}
    checks = tuple(b-1 for b in split.cuts)
    _fetch(sources, checks, labels, inspect)
    return _execute(sources, split, labels, [checks] if checks else [], inspect)
