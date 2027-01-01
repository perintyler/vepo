"""Recover one discrepancy per row and column. See PERMUTATION.md."""
from dataclasses import dataclass
import re

from alternatives import _fetch
from portfolio import full_id
from reads import Source
from visibility import syntax
from witness import Probe


@dataclass(frozen=True)
class Recovery:
    columns: tuple[int, ...]
    batches: tuple[tuple[tuple[int, int], ...], ...]
    sources: int


def _cuts(prefix):
    """Maximize newly covered cells with at most one cut per available interval."""
    best = [0]
    take = [False]
    for c in range(1, len(prefix)):
        # The first row below c has the shortest excluded prefix below c.
        # Earlier cuts through that prefix cannot conflict with c.
        # At an already closed boundary the cut has zero weight.
        previous = min(prefix[c], c - 1)
        score = best[previous] + sum(max(0, c - x) for x in prefix[c:])
        take.append(score > best[-1])
        best.append(max(score, best[-1]))
    c = len(prefix) - 1
    chosen = set()
    while c > 0:
        if take[c]:
            chosen.add(c)
            c = prefix[c]
        else:
            c -= 1
    return chosen


def _validate(panel):
    if type(panel) is not tuple or not 1 <= len(panel) <= 128:
        raise ValueError("expected a square tuple with side 1 to 128")
    seen = set()
    for row in panel:
        if type(row) is not tuple or len(row) != len(panel):
            raise ValueError("expected a square tuple")
        for p in row:
            if (type(p) is not Probe or type(p.source) is not Source
                    or type(p.expected_fault) is not bool):
                raise ValueError("expected a saved syntax probe")
            s = p.source
            if (type(s.delta) is not str or not full_id(s.delta)
                    or type(s.path) is not str or len(s.path) > 1024
                    or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                    or any(v in ("", ".", "..") for v in s.path.split("/"))):
                raise ValueError("expected a saved ID and a literal Python path")
            if s in seen:
                raise ValueError("expected distinct saved sources")
            seen.add(s)


def recover(panel, *, trusted_permutation, inspect=syntax):
    """Infer the disagreeing column in each row under externally trusted margins."""
    if trusted_permutation is not True:
        raise ValueError("requires exactly one disagreement per row and column")
    _validate(panel)
    n = len(panel)
    rows = list(range(n))
    cols = list(range(n))
    prefix = [0] * n
    found = {}
    batches = []
    cache = {}
    remaining = n * (n - 1) // 2
    while cuts := _cuts(prefix):
        # In zero-based coordinates the cut c precedes row c.
        cut = 0
        wave = []
        for i, r in enumerate(rows):
            if i in cuts:
                cut = i
            wave.extend((r, c) for c in cols[prefix[i]:cut])
            prefix[i] = max(cut, prefix[i])
        if not wave or len(wave) > remaining:
            raise RuntimeError("invalid cut budget")
        remaining -= len(wave)
        batches.append(tuple(wave))
        _fetch(panel, wave, cache, inspect)
        retired = set()
        for r, c in wave:
            p = panel[r][c]
            if cache[p.source] != p.expected_fault:
                if r in found or c in retired:
                    raise ValueError("observed conflicting disagreements")
                found[r] = c
                retired.add(c)

        # Translate old prefix lengths into counts of surviving columns.
        counts = [0]
        for c in cols:
            counts.append(counts[-1] + (c not in retired))
        cols = [c for c in cols if c not in retired]
        prefix = [counts[x] for r, x in zip(rows, prefix, strict=True) if r not in found]
        rows = [r for r in rows if r not in found]
        if any(x > i for i, x in enumerate(prefix)):
            raise ValueError("observations exclude every permutation")

    # Every remaining row excludes all earlier columns.
    found.update(zip(rows, cols, strict=True))
    return Recovery(tuple(found[i] for i in range(n)), tuple(batches), len(cache))
