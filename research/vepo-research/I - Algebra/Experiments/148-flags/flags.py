"""Exact temporal comparison scheduling at fixed author count."""

from dataclasses import dataclass

from checkpoints import line
from evidence import partition, join, full


def bound(k, h):
    """Number of weak partition flags of length h."""
    s = [[0]*(k+1) for _ in range(k+1)]
    s[0][0] = 1
    for n in range(1, k+1):
        for j in range(1, n+1):
            s[n][j] = j*s[n-1][j]+s[n-1][j-1]
    f = [1]*(k+1)
    for _ in range(h):
        f = [sum(s[n][j]*f[j] for j in range(n+1)) for n in range(k+1)]
    return f[k]


@dataclass(frozen=True)
class Optimum:
    cost: int
    probes: tuple
    width: int
    peak: int
    transitions: int


def solve(k, frames, offers):
    """offers[t] contains (u,v,price) triples. None if infeasible."""
    if type(k) is not int or k < 1 or len(offers) != len(frames):
        raise ValueError("invalid dimensions")
    intervals = line(frames, [1]*len(frames)).kernels
    starts = {a for a, b in intervals}
    ends = {b for a, b in intervals}
    active = width = transitions = 0
    peak = 1
    dp = {(): (0, None)}
    discrete = tuple(range(k))
    for t, options in enumerate(offers):
        if t in starts:
            active += 1
            width = max(width, active)
            dp = {x+(discrete,): val for x, val in dp.items()}
        for u, v, c in options:
            if type(c) is not int or c < 0:
                raise ValueError("invalid price")
            p = partition(k, [(u, v)])
            more = dp.copy()
            for x, (score, tail) in dp.items():
                transitions += 1
                y = tuple(join(a, p) for a in x)
                if y not in more or more[y][0] > score+c:
                    more[y] = (score+c, ((t, u, v), tail))
            dp = more
            peak = max(peak, len(dp))
        if t in ends:
            active -= 1
            dp = {x[1:]: val for x, val in dp.items() if full(x[0])}
            if not dp:
                return None
    score, ptr = dp[()]
    probes = []
    while ptr:
        p, ptr = ptr
        probes.append(p)
    return Optimum(score, tuple(reversed(probes)), width, peak, transitions)
