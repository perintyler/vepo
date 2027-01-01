"""Exact probe / round / empty budget for single-path vacancy."""
from functools import cache

from guards import _valid, prefixes


@cache
def _choice(q, rounds, empty):
    # A zero cut denotes direct simultaneous probes.
    best = (empty, 0)
    if rounds > 1:
        for c in range(1, min(q - 1, empty) + 1):
            left = _choice(q - c, rounds - 1, empty - c)[0]
            right = _choice(q - c, rounds - 1, q - c)[0]
            if left + c * right > best[0]:
                best = left + c * right, c
    return best


def capacity(q, rounds, empty):
    """Greatest path length with all three bounds, positive round limit."""
    if (any(type(x) is not int for x in (q, rounds, empty)) or
            not 0 <= empty <= q or rounds < 1):
        raise ValueError("bad budget")
    return _choice(q, min(rounds, max(1, q)), empty)[0]


def locate(index, path, q, rounds, empty):
    """Return vacancy and batch sizes. Charge all probes in a batch."""
    _valid(path)
    keys = (*prefixes(path), path)
    if capacity(q, rounds, empty) < len(keys):
        raise ValueError("insufficient budget")
    lo, hi = 0, len(keys)
    trace = []
    while hi > lo:
        rounds = min(rounds, max(1, q))
        _, c = _choice(q, rounds, empty)
        if hi - lo <= empty:
            trace.append(hi - lo)
            checks = [index.check(index.counts[p] == 0) if p == path
                      else index.leaf(p) is None for p in keys[lo:hi]]
            return all(checks), tuple(trace)
        left = capacity(q - c, rounds - 1, empty - c)
        right = capacity(q - c, rounds - 1, q - c)
        q -= c
        rounds -= 1
        cuts = list(range(lo + left, hi, right))
        if not cuts:
            empty -= c
            continue
        trace.append(len(cuts))
        answers = [index.check(index.counts[keys[i]] > 0) for i in cuts]
        j = sum(answers)
        lo, hi = ([lo] + cuts + [hi])[j:j + 2]
        empty = q if j else empty - c
    return True, tuple(trace)
