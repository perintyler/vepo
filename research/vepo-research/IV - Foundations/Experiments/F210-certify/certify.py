"""Certify permutation discrepancies under optional credible caps. See CERTIFY.md."""
from dataclasses import dataclass
from math import comb

from alternatives import _fetch
from permutation import _cuts, _validate
from visibility import syntax


@dataclass(frozen=True)
class Certificate:
    columns: tuple[int, ...] | None
    batches: tuple[tuple[tuple[int, int], ...], ...]
    sources: int
    limit: int


def _indices(names, n):
    if (type(names) is not tuple or any(type(i) is not int or not 0 <= i < n for i in names)
            or len(set(names)) != len(names)):
        raise ValueError("expected a tuple of distinct zero-based indices")
    return set(names)


def certify(panel, *, row_caps=(), column_caps=(), total_cap=False, inspect=syntax):
    """Return observed hits on acceptance, or None in columns on rejection.

    Named lines must each have at most one discrepancy. Alternatively total_cap
    promises at most n across the entire panel. Without evidence inspect all cells.
    """
    _validate(panel)
    n = len(panel)
    a = _indices(row_caps, n)
    b = _indices(column_caps, n)
    if type(total_cap) is not bool or (total_cap and (a or b)):
        raise ValueError("choose a Boolean total cap or named line caps")
    extra = 0 if total_cap else max(0, n - len(a) - len(b))
    limit = comb(n, 2) + n + comb(extra, 2)
    cache = {}
    batches = []
    hits = {}
    occupied = set()

    def finish(columns=None):
        return Certificate(columns, tuple(batches), len(cache), limit)

    def observe(wave):
        if not wave:
            return True
        if len(cache) + len(wave) > limit:
            raise RuntimeError("certificate work bound exceeded")
        batches.append(tuple(wave))
        _fetch(panel, wave, cache, inspect)
        for r, c in wave:
            p = panel[r][c]
            if cache[p.source] != p.expected_fault:
                if r in hits or c in occupied:
                    return False
                hits[r] = c
                occupied.add(c)
        return True

    # Check every cell outside both sets of caps. Its surviving zeros
    # form a lower-left rectangle of the ordered board.
    if total_cap:
        rows = list(range(n))
        cols = list(range(n))
        prefix = [0] * n
    else:
        x = sorted(set(range(n)) - a)
        y = sorted(set(range(n)) - b)
        if not observe([(r, c) for r in x for c in y]):
            return finish()
        x = [r for r in x if r not in hits]
        y = [c for c in y if c not in occupied]
        if len(x) > len(b):  # too few capped columns for uncapped rows
            return finish()
        rows = sorted(a) + x
        cols = y + sorted(b)
        prefix = [0] * len(a) + [len(y)] * len(x)

    while cuts := _cuts(prefix):
        # Select every question before the batch's first observation.
        wave = []
        cut = 0
        for i, r in enumerate(rows):
            if i in cuts:
                cut = i
            wave.extend((r, c) for c in cols[prefix[i]:cut])
            prefix[i] = max(prefix[i], cut)
        if not observe(wave):
            return finish()
        # Each old prefix loses the retired columns within it.
        counts = [0]
        for c in cols:
            counts.append(counts[-1] + (c not in occupied))
        cols = [c for c in cols if c not in occupied]
        prefix = [counts[t] for r, t in zip(rows, prefix, strict=True) if r not in hits]
        rows = [r for r in rows if r not in hits]
        if any(t > i for i, t in enumerate(prefix)):
            return finish()

    # All remaining positions are forced only under the permutation hypothesis.
    if not observe(tuple(zip(rows, cols, strict=True))) or len(hits) != n:
        return finish()
    return finish(tuple(hits[r] for r in range(n)))
