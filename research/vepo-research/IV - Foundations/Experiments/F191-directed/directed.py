"""Acquire and verify a 44-row panel. See DIRECTED.md."""
from dataclasses import dataclass
from functools import cache
import re

from alternatives import Result, _fetch, _forced, _next, _validate
from visibility import syntax
from witness import Rejected


@dataclass(frozen=True)
class Advice:
    hint: str
    batches: tuple[tuple[tuple[int, int], ...], ...]
    sources: int


_LABELS = tuple(i for i in range(1, 16) for _ in range(2 if i == 1 else 3))


def _syndrome(active):
    value = 0
    for i in active:
        value ^= _LABELS[i]
    return value


@cache
def _layout(skip):
    # If a unit-vector group is missing, replace its pivot by the sum
    # with another unit. Precompute all 16 solutions on the basis.
    basis = tuple(unit if unit != skip else unit ^ (2 if unit == 1 else 1)
                  for unit in (1, 2, 4, 8))
    pivots = tuple(_LABELS.index(v) for v in basis)
    free = tuple(i for i, label in enumerate(_LABELS) if label != skip and i not in pivots)
    solutions = {}
    for mask in range(16):
        indices = tuple(i for j, i in enumerate(pivots) if mask & (1 << j))
        solutions[_syndrome(indices)] = indices
    return free, solutions


def _encode(active, skip, flag):
    free, _ = _layout(skip)
    data = "".join("1" if i in active else "0" for i in free)
    if not skip:
        return "0" + data + str(int(flag))
    # Label one has two copies and hence an extra free bit.
    return ("1000" if skip == 1 else f"1{skip:04b}") + data


def _decode(hint):
    if type(hint) is not str or not re.fullmatch("[01]{42}", hint):
        raise Rejected("expected 42 bits")
    if hint[0] == "0":
        skip, data, flag = 0, hint[1:-1], int(hint[-1])
    else:
        skip = max(1, int(hint[1:5], 2))
        data, flag = hint[4 if skip == 1 else 5:], 0
    free, solutions = _layout(skip)
    active = {i for i, b in zip(free, data, strict=True) if b == "1"}
    active.update(solutions[skip ^ _syndrome(active)])
    return active, flag


def _check(panel):
    if type(panel) is not tuple or len(panel) != 44:
        raise ValueError("expected a tuple of 44 rows")
    _validate(panel)


def _agrees(probe, seen):
    return seen[probe.source] == probe.expected_fault


def prepare(panel, inspect=syntax):
    """Read the second position of each row, then at most one third position."""
    _check(panel)
    seen = {}
    batches = [tuple((i, 1) for i in range(44))]
    _fetch(panel, batches[0], seen, inspect)
    active = {i for i, row in enumerate(panel) if _agrees(row[1], seen)}
    skip = _syndrome(active)
    flag = False
    if skip:
        for i, label in enumerate(_LABELS):
            if label == skip and i in active:
                active.remove(i)
                batches.append(((i, 2),))
                _fetch(panel, batches[-1], seen, inspect)
                flag = _agrees(panel[i][2], seen)
                skip = 0
                break
    return Advice(_encode(active, skip, flag), tuple(batches), len(seen))


def verify(panel, hint, inspect=syntax):
    """Make at most three independent reads per row. Reject any unresolved row."""
    _check(panel)
    active, flag = _decode(hint)
    other = (2 + flag, 3 - flag, 1, 0)
    plans = [("serial", (0, 1, 2, 3) if i in active else other) for i in range(44)]
    rows = [[None] * 4 for _ in panel]
    seen, batches = {}, []
    for _ in range(3):
        batch = tuple((i, j) for i, row in enumerate(rows) for j in _next(plans[i], row))
        if not batch:
            break
        batches.append(batch)
        _fetch(panel, batch, seen, inspect)
        for i, j in batch:
            rows[i][j] = _agrees(panel[i][j], seen)
    return Result(tuple(map(_forced, rows)), tuple(batches), len(seen))
