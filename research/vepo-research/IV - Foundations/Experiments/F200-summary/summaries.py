"""Maintain prefix counts over immutable syntax probes. See SUMMARIES.md."""
from collections import defaultdict
from dataclasses import dataclass
from math import isqrt
import re

from alternatives import _fetch
from portfolio import full_id
from reads import Source
from visibility import syntax
from witness import Probe


@dataclass(frozen=True)
class Plan:
    mode: str
    rounds: int
    records: tuple[tuple[int, ...], ...]
    reads: tuple[tuple[int, ...], ...]
    writes: tuple[tuple[int, ...], ...]
    peak: int
    memberships: int


@dataclass(frozen=True)
class Update:
    sources: int
    waves: tuple[tuple[int, ...], ...]
    writes: int


def plan(n, queries, mode="auto"):
    """Compare two layouts by peak writes, breaking ties by total memberships."""
    if (type(n) is not int or type(queries) is not int
            or not 1 <= queries <= n <= 1024 or n % queries):
        raise ValueError("expected 1 to 1024 positions divisible by a positive query budget")
    if mode == "auto":
        return min((plan(n, queries, name) for name in ("interval", "rotate")),
                   key=lambda p: (p.peak, p.memberships))
    if mode not in ("interval", "rotate"):
        raise ValueError("unknown index layout")
    h = n // queries
    k = h if mode == "interval" else isqrt(h)
    m = n - h
    records = {}
    reads = [()]

    def record(indices):
        key = tuple(indices)
        return records.setdefault(key, len(records))

    # Complete checkpoints plus a short partial block.
    for start in range(0, m, k):
        base = tuple(record(range(i, min(i + h, start))) for i in range(0, start, h))
        for end in range(start + 1, min(start + k, m) + 1):
            reads.append(base + (record(range(start, end)),))

    # One record per complete color representative set, extended on each arrival.
    for epoch, start in enumerate(range(0, h, k)):
        fresh = []
        fixed = [[] for _ in range(queries - 1)]
        for color in range(h):
            column = list(range(color, m + start, h))
            if color < start:
                fresh.append(column.pop(epoch % queries))
            for group, position in zip(fixed, column, strict=True):
                group.append(position)
        base = tuple(record(sorted(group)) for group in fixed)
        for color in range(start, min(h, start + k)):
            fresh.append(m + color)
            reads.append(base + (record(sorted(fresh)),))

    writes = [[] for _ in range(n)]
    for support, j in records.items():
        for i in support:
            writes[i].append(j)
    return Plan(mode, h, tuple(records), tuple(reads), tuple(map(tuple, writes)),
                max(map(len, writes)), sum(map(len, writes)))


def _observe(probes, inspect):
    for p in probes:
        if (type(p) is not Probe or type(p.expected_fault) is not bool
                or type(p.source) is not Source):
            raise ValueError("expected saved syntax probes")
        s = p.source
        if (type(s.delta) is not str or not full_id(s.delta)
                or type(s.path) is not str or len(s.path) > 1024
                or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                or any(v in ("", ".", "..") for v in s.path.split("/"))):
            raise ValueError("expected full saved IDs and literal Python paths")
    seen = {}
    _fetch((probes,), [(0, i) for i in range(len(probes))], seen, inspect)
    return [int(seen[p.source] != p.expected_fault) for p in probes], len(seen)


class Index:
    """Single-owner index. All prefix lengths include zero. Positions are zero-based."""

    def __init__(self, panel, queries, mode="auto", inspect=syntax):
        if type(panel) is not tuple:
            raise ValueError("expected a tuple of probes")
        self.layout = plan(len(panel), queries, mode)
        self._inspect = inspect
        self._panel = list(panel)
        self._bits, self.initial_sources = _observe(panel, inspect)
        self._sums = [sum(self._bits[i] for i in support) for support in self.layout.records]

    @property
    def panel(self):
        return tuple(self._panel)

    def prefix(self, length):
        """Count disagreements in the first length positions."""
        if type(length) is not int or not 0 <= length <= len(self._bits):
            raise ValueError("invalid prefix length")
        return sum(self._sums[j] for j in self.layout.reads[length])

    def replace(self, edits):
        """Inspect every replacement before publishing any changes to the index."""
        if type(edits) is not dict or any(type(i) is not int or not 0 <= i < len(self._bits)
                                         for i in edits):
            raise ValueError("expected a dict mapping valid positions to probes")
        updates = tuple(sorted(edits.items()))
        values, sources = _observe(tuple(p for _, p in updates), self._inspect)
        groups = defaultdict(list)
        for (i, p), value in zip(updates, values, strict=True):
            self._panel[i] = p
            if value != self._bits[i]:
                groups[i % self.layout.rounds].append(i)
        # Execute each conflict-free wave sequentially in this reference implementation.
        waves = tuple(tuple(groups[k]) for k in sorted(groups))
        writes = 0
        for wave in waves:
            for i in wave:
                self._bits[i] ^= 1
                delta = 1 if self._bits[i] else -1
                for j in self.layout.writes[i]:
                    self._sums[j] += delta
                    writes += 1
        return Update(sources, waves, writes)
