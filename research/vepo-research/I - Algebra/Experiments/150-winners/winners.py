"""Price representatives by exact future coverage, for small author sets."""

from functools import lru_cache

from checkpoints import line
from evidence import partition, join, full
from parity import parts, vector


@lru_cache(maxsize=16)
def _suffixes(k, length):
    if length not in (1, 2):
        raise ValueError("expected one or two open obligations")
    p = [partition(k, ((i, m.index(x)) for i, x in enumerate(m))) for m in parts(k, k)]
    flags = ((a,) for a in p) if length == 1 else (
        (a, b) for a in p for b in p if join(a, b) == a)
    return tuple(vector(g, True) for g in flags)


@lru_cache(maxsize=16384)
def mask(f):
    """A bit for every future flag accepting the given past."""
    left = vector(f)
    return sum(((left & right).bit_count() % 2) << i
               for i, right in enumerate(_suffixes(len(f[0]), len(f))))


def winners(table):
    """Stable item[0] price order. Keep exactly the first winners."""
    seen = 0
    result = {}
    for flag, item in sorted(table.items(), key=lambda x: x[1][0]):
        coverage = mask(flag)
        if coverage & ~seen:
            result[flag] = item
            seen |= coverage
    return result


def solve(k, frames, offers):
    """Return (price, selected probes, peak retained flags, attempts) or None."""
    if type(k) is not int or k < 1 or len(offers) != len(frames):
        raise ValueError("invalid dimensions")
    windows = line(frames, [1]*len(frames)).kernels
    starts = {a for a, b in windows}
    ends = {b for a, b in windows}
    dp = {(): (0, None)}
    peak, attempts, width = 1, 0, 0
    for t, options in enumerate(offers):
        if t in starts:
            dp = {x+(tuple(range(k)),): item for x, item in dp.items()}
            width += 1
        for u, v, c in options:
            if type(c) is not int or c < 0:
                raise ValueError("invalid price")
            edge = partition(k, [(u, v)])
            new = dp.copy()
            for x, (cost, tail) in dp.items():
                attempts += 1
                y = tuple(join(a, edge) for a in x)
                if y not in new or cost+c < new[y][0]:
                    new[y] = (cost+c, ((t, u, v), tail))
            dp = winners(new) if 0 < width <= 2 else new
            peak = max(peak, len(dp))
        if t in ends:
            width -= 1
            dp = {x[1:]: val for x, val in dp.items() if full(x[0])}
            if not dp:
                return None
    cost, ptr = dp[()]
    out = []
    while ptr:
        edge, ptr = ptr
        out.append(edge)
    return cost, tuple(reversed(out)), peak, attempts
