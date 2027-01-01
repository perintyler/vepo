"""Make one grouping valid for every interleaving of a refined job order."""
from typing import NamedTuple

from channels import Channels
from progress import _bits
from residuals import upsets


def batches(down, teams, seq):
    """Recover a minimum grouping for the given order."""
    base = Channels(down, teams, seq)
    rank = {v: i for i, v in enumerate(seq)}
    out = []
    for tests in base.tests.values():
        last = -1
        for t in sorted(tests, key=lambda t: rank[t.last.bit_length()-1]):
            if any(rank[i] > last for i in _bits(t.direct)):
                last = rank[t.last.bit_length()-1]
                out.append([])
            out[-1].append((t.direct, t.need))
    return out


def requirements(groups):
    rows = set()
    for g in groups:
        mask = 0
        for c, d in g:
            mask |= c
        for c, d in g:
            rows.update((v, d) for v in _bits(mask & ~d))
    return sorted(rows)


def layers(down, rows):
    """Earliest parallel reverse peel, returned as forward layer masks."""
    up = upsets(down)
    left = (1 << len(down))-1
    result = []
    while left:
        available = sum(1 << i for i in _bits(left) if up[i] & left == 1 << i)
        for i, d in rows:
            if not d & ~left:
                available &= ~(1 << i)
        if not available:
            return None
        result.append(available)
        left ^= available
    return result[::-1]


def extend(down, i, j):
    """Close a single i < j insertion."""
    if down[i] >> j & 1:
        raise ValueError("cycle")
    return tuple(x | down[i] if x >> j & 1 else x for x in down)


class Freedom(NamedTuple):
    order: tuple
    added: int
    visits: int


def sparse(down, rows, *, height=None, limit=100000):
    """Minimize newly comparable pairs for a fixed grouping and optional height."""
    best = None
    visited = set()
    initial = sum(v.bit_count() for v in down)

    def search(order):
        nonlocal best
        if order in visited:
            return
        if len(visited) >= limit:
            raise OverflowError("closure budget")
        visited.add(order)
        extra = sum(v.bit_count() for v in order)-initial
        if best is not None and extra >= best[0]:
            return
        if height is not None:
            waves = layers(order, rows)
            if waves is None or len(waves) > height:
                return
        up = upsets(order)
        choices = None
        for i, d in rows:
            if up[i] & d:
                continue
            options = [(i, j) for j in _bits(d & ~order[i]) if up[j] & d == 1 << j]
            if not options:
                return
            if choices is None or len(options) < len(choices):
                choices = options
        if choices is None:
            best = extra, order
            return
        for i, j in choices:
            search(extend(order, i, j))

    search(tuple(down))
    return None if best is None else Freedom(best[1], best[0], len(visited))
