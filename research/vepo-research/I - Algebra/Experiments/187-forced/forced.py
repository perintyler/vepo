"""Preflight capacity curve by counts conditioned on future job requirements."""

from dataclasses import dataclass

from progress import _bits


@dataclass(frozen=True)
class Curve:
    plans: tuple
    width: int
    peak: int
    steps: int
    comparisons: int


def _requirements(down, cap):
    req = [None]*(len(down)+1)
    req[-1] = (0,)
    for i in reversed(range(len(down))):
        before = (1 << i)-1
        prior = down[i] & before
        want = {v & before for v in req[i+1]}
        want.update([v | prior for v in want])
        if len(want) > cap:
            raise OverflowError("requirement width")
        req[i] = tuple(sorted(want))
    return req


def capacity(sizes, down, cap=50_000, budget=2_000_000, comparisons=1_000_000):
    """One minimum (label count, selected counts) for each retention target."""
    sizes, down = tuple(sizes), tuple(down)
    if len(sizes) != len(down) or any(m <= 0 for m in sizes):
        raise ValueError("positive sizes required")
    for i, d in enumerate(down):
        if d < 0 or d.bit_length() != i+1 or any(down[j] & ~d for j in _bits(d)):
            raise ValueError("expected inclusive transitive predecessor masks")
    req = _requirements(down, cap)
    up = [sum(1 << j for j, row in enumerate(down) if j > i and row >> i & 1)
          for i in range(len(down))]
    table = {(0, 0): [((1,), 0)]}
    steps = checks = 0
    peak = 1
    for i, m in enumerate(sizes):
        loc = {x: j for j, x in enumerate(req[i])}
        prefix = (1 << i)-1
        moves = [(loc[x & prefix], -1 if x >> i else loc[x | (down[i] & prefix)])
                 for x in req[i+1]]
        buckets = {}
        states = 0
        for (t, ban), plans in table.items():
            for v, digits in plans:
                for k in range(1 if ban >> i & 1 else m+1):
                    steps += 1
                    if steps > budget:
                        raise OverflowError("transition budget")
                    w = tuple(v[a] if b < 0 else (v[a] << k)+(v[b] if k < m else 0)
                              for a, b in moves)
                    future = (ban & ~(1 << i)) | (up[i] if k < m else 0)
                    candidates = buckets.setdefault((t+k, future), {})
                    if w not in candidates:
                        states += 1
                        if states > cap:
                            raise OverflowError("vector budget")
                        candidates[w] = digits*(m+1)+k
        table = {}
        for state, candidates in buckets.items():
            keep = []
            for w in sorted(candidates):
                for u, _ in keep:
                    checks += 1
                    if checks > comparisons:
                        raise OverflowError("dominance budget")
                    if all(a <= b for a, b in zip(u, w)):
                        break
                else:
                    keep.append((w, candidates[w]))
            table[state] = keep
        peak = max(peak, sum(map(len, table.values())))
    result = []
    for t in range(sum(sizes)+1):
        (v,), digits = table[t, 0][0]
        xs = []
        for m in reversed(sizes):
            digits, k = divmod(digits, m+1)
            xs.append(k)
        result.append((v, tuple(reversed(xs))))
    return Curve(tuple(result), max(map(len, req)), peak, steps, checks)
