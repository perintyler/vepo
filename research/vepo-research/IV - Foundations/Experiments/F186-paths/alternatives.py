"""Check two alternative pairs per row under a hard work cap. See ALTERNATIVES.md."""
from collections import defaultdict
from dataclasses import dataclass
import re

from portfolio import full_id
from reads import Source
from visibility import syntax
from witness import Probe, Rejected


@dataclass(frozen=True)
class Result:
    passed: tuple[bool, ...]
    batches: tuple[tuple[tuple[int, int], ...], ...]
    sources: int


def _order(p, i, j):
    a, c = 2 * p + i, 2 * (1 - p) + j
    return a, a ^ 1, c, c ^ 1


# A hint selects a single schedule for the entire panel.
_CHOICES = {
    1: (("all", _order(0, 0, 0)),),
    2: (("pair", _order(0, 0, 0)), ("pair", _order(1, 0, 0)),
        ("split", _order(0, 0, 0)), ("split", _order(0, 1, 1))),
    3: tuple((kind, _order(p, i, i ^ p if kind == "late" else i))
             for kind in ("late", "both") for p in range(2) for i in range(2)),
    4: (("serial", _order(0, 0, 0)), ("serial", _order(1, 1, 1))),
}


def limits(rows, waves):
    """Return the logical read cap and fixed advice width."""
    if type(rows) is not int or not 1 <= rows <= 4096:
        raise ValueError("expected 1 to 4096 rows")
    if type(waves) is not int or waves not in _CHOICES:
        raise ValueError("expected 1 to 4 waves")
    n, d = ((4, 1), (10, 3), (37, 12), (3, 1))[waves - 1]
    return rows * n // d, len(_CHOICES[waves]).bit_length() - 1


def _next(choice, row):
    """Previously observed entries are Boolean. The others are None."""
    kind, order = choice
    a, b, c, d = order
    if row[a] is None:
        if kind == "all":
            return order
        if kind == "pair":
            return a, b
        if kind == "split":
            return a, c
        return (a,)
    if kind == "split":
        return tuple(y for x, y in ((a, b), (c, d)) if row[x] and row[y] is None)
    if row[a]:
        if row[b] is None:
            return (b, c) if kind == "both" else (b,)
        if row[b]:
            return ()
    if row[c] is None:
        if kind == "pair" or (kind == "late" and row[a]):
            return c, d
        return (c,)
    return (d,) if row[c] and row[d] is None else ()


def _cost(choice, labels):
    total = 0
    for answers in labels:
        row = [None] * 4
        while batch := _next(choice, row):
            total += len(batch)
            for j in batch:
                row[j] = answers[j]
    return total


def advise(labels, waves):
    """Worker side. Each input bit is agreement with the requested expectation."""
    if type(labels) is not tuple:
        raise ValueError("expected an ordered tuple")
    _, width = limits(len(labels), waves)
    for row in labels:
        if type(row) is not tuple or len(row) != 4 or any(type(x) is not bool for x in row):
            raise ValueError("expected four Boolean agreements per row")
    choices = _CHOICES[waves]
    index = min(range(len(choices)), key=lambda k: _cost(choices[k], labels))
    return format(index, f"0{width}b") if width else ""


def _validate(panel):
    for row in panel:
        if type(row) is not tuple or len(row) != 4:
            raise ValueError("expected four probes per row")
        for p in row:
            if (type(p) is not Probe or type(p.expected_fault) is not bool
                    or type(p.source) is not Source):
                raise ValueError("expected a saved source and Boolean expectation")
            s = p.source
            if (type(s.delta) is not str or not full_id(s.delta)
                    or type(s.path) is not str or len(s.path) > 1024
                    or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                    or any(v in ("", ".", "..") for v in s.path.split("/"))):
                raise ValueError("expected full saved IDs and literal Python paths")


def _fetch(panel, batch, cache, inspect):
    groups = defaultdict(dict)
    for i, j in batch:
        s = panel[i][j].source
        if s not in cache:
            groups[s.delta][s.path] = None
    for delta, group in groups.items():
        names = tuple(group)
        for start in range(0, len(names), 64):
            part = names[start:start + 64]
            reply = inspect(delta, part)
            if (type(reply) is not dict or reply.keys() != set(part)
                    or any(type(k) is not str or type(v) is not bool for k, v in reply.items())):
                raise ValueError("expected one fault flag per requested source")
            for path in part:
                cache[Source(delta, path)] = reply[path]


def _forced(row):
    pairs = (row[:2], row[2:])
    if any(pair == [True, True] for pair in pairs):
        return True
    if all(False in pair for pair in pairs):
        return False
    raise Rejected("unresolved result")


def verify(panel, waves, hint, inspect=syntax):
    """Return forced results or reject before issuing an over-budget batch."""
    if type(panel) is not tuple:
        raise ValueError("expected an ordered tuple")
    left, width = limits(len(panel), waves)
    if type(hint) is not str or len(hint) != width or not re.fullmatch("[01]*", hint):
        raise Rejected("invalid hint")
    _validate(panel)
    choice = _CHOICES[waves][int(hint or "0", 2)]
    cache, batches = {}, []
    rows = [[None] * 4 for _ in panel]
    for _ in range(waves):
        batch = tuple((i, j) for i, row in enumerate(rows) for j in _next(choice, row))
        if not batch:
            break
        if len(batch) > left:
            raise Rejected("schedule exceeds the work cap")
        left -= len(batch)
        batches.append(batch)
        _fetch(panel, batch, cache, inspect)
        for i, j in batch:
            p = panel[i][j]
            rows[i][j] = cache[p.source] == p.expected_fault
    return Result(tuple(map(_forced, rows)), tuple(batches), len(cache))
