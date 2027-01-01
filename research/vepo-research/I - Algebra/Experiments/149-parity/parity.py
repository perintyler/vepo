"""Minimum-price representatives for one or two live lifetime intervals."""

from dataclasses import dataclass
from functools import lru_cache

from checkpoints import line
from evidence import partition, join, full


def parts(k, cap):
    """Restricted growth strings as block indices."""
    def visit(t, size):
        if len(t) == k:
            yield t
        else:
            for j in range(min(cap, size+1)):
                yield from visit(t+(j,), max(j+1, size))
    yield from visit((), 0)


def _refines(p, m):
    return all(m[i] == m[a] for i, a in enumerate(p))


@lru_cache(maxsize=16384)
def vector(flag, right=False):
    """Packed feature vector. Give both flags in coarsest-first order."""
    if not flag:
        return 1
    if len(flag) > 2:
        raise ValueError("use at width at most two")
    coarse, fine = flag[0], flag[-1]
    width = len(flag)
    bits = 1
    offset = 1
    for m in parts(len(fine), 2*width):
        r = 1+max(m)
        if r == 1:
            continue
        if _refines(fine, m):
            if width == 1:
                digit = 1
            elif r == 2:
                a = int(_refines(coarse, m))
                digit = 1 | (a<<1)
                # Row coordinates [top,m], column should be [m,top+m].
                if right:
                    digit = a | ((1^a)<<1)
            else:
                masks = (1, 2, 4) if r == 3 else (3, 5, 9)
                x, y, z = (_refines(coarse, tuple((a>>b)&1 for b in m))
                           for a in masks)
                if right:
                    x, y = y, x
                digit = (x^z) | ((y^z)<<1)
            bits |= digit<<offset
        offset += width
    return bits


@dataclass
class Stats:
    attempts: int = 0
    peak: int = 1
    eliminated: int = 0
    xors: int = 0


def reduce_costs(table, stats):
    """Keep a minimum-weight row basis. Preserve one optimum per continuation."""
    kept, basis = {}, {}
    for flag, item in sorted(table.items(), key=lambda entry: entry[1][0]):
        row = vector(flag)
        while row:
            pivot = row.bit_length()-1
            if pivot not in basis:
                basis[pivot] = row
                kept[flag] = item
                break
            row ^= basis[pivot]
            stats.xors += 1
        else:
            stats.eliminated += 1
    return kept


def solve(k, frames, offers):
    """Return (cost, probes, stats) or None. Exact also outside width two."""
    if type(k) is not int or k < 1 or len(offers) != len(frames):
        raise ValueError("invalid dimensions")
    intervals = line(frames, [1]*len(frames)).kernels
    starts = {a for a, b in intervals}
    ends = {b for a, b in intervals}
    dp = {(): (0, None)}
    stats = Stats()
    width = 0
    for t, options in enumerate(offers):
        if t in starts:
            width += 1
            dp = {x+(tuple(range(k)),): v for x, v in dp.items()}
        for u, v, cost in options:
            if type(cost) is not int or cost < 0:
                raise ValueError("invalid price")
            edge = partition(k, [(u, v)])
            new = dp.copy()
            for x, (c, trace) in dp.items():
                stats.attempts += 1
                y = tuple(join(p, edge) for p in x)
                if y not in new or c+cost < new[y][0]:
                    new[y] = (c+cost, ((t, u, v), trace))
            dp = reduce_costs(new, stats) if 0 < width <= 2 else new
            stats.peak = max(stats.peak, len(dp))
        if t in ends:
            width -= 1
            dp = {x[1:]: v for x, v in dp.items() if full(x[0])}
            if not dp:
                return None
    price, ptr = dp[()]
    probes = []
    while ptr:
        p, ptr = ptr
        probes.append(p)
    return price, tuple(reversed(probes)), stats
