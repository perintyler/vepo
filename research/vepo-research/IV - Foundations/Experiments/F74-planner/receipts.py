"""Verify a nonadditive measurement across disjoint edit sets. See RECEIPTS.md."""
from dataclasses import dataclass
from fractions import Fraction as Q


def _number(x):
    if type(x) not in (int, Q):
        raise ValueError("expected an integer or Fraction")
    return Q(x)


@dataclass(frozen=True)
class Band:
    lo: Q
    hi: Q

    def __post_init__(self):
        if _number(self.lo) > _number(self.hi):
            raise ValueError("reversed measurement interval")


def _band(x):
    if isinstance(x, Band):
        return x
    value = _number(x)
    return Band(value, value)


@dataclass(frozen=True)
class Witness:
    left: int
    right: int
    effect: Band


@dataclass(frozen=True)
class Result:
    witness: Witness | None
    batches: tuple[tuple[int, ...], ...]
    readings: tuple[tuple[int, Band], ...]
    slack: Q | None


class _Log:
    def __init__(self, empty, singles, full):
        self.data = {0: _band(empty)}
        for i, x in enumerate(singles):
            self.data[1 << i] = _band(x)
        self.n = len(self.data) - 1
        if self.n < 2:
            raise ValueError("at least two edits required")
        self.data[(1 << self.n) - 1] = _band(full)
        self.batches = []

    def collect(self, masks, observe):
        batch = tuple(dict.fromkeys(m for m in masks if m not in self.data))
        if not batch:
            return
        values = tuple(map(_band, observe(batch)))
        if len(values) != len(batch):
            raise ValueError("expected one reply per requested mask")
        self.data.update(zip(batch, values))
        self.batches.append(batch)

    def result(self, pairs, slack=None):
        found = None
        for p, q in pairs:
            a, b, c, z = (self.data[m] for m in (p, q, p | q, 0))
            effect = Band(c.lo - a.hi - b.hi + z.lo, c.hi - a.lo - b.lo + z.hi)
            if effect.lo > 0 or effect.hi < 0:
                found = Witness(p, q, effect)
                break
        return Result(found, tuple(self.batches), tuple(self.data.items()), slack)


def schedule(n, waves):
    """Smallest worst-case exact prefix budget, spread across at most waves."""
    if type(n) is not int or n < 2 or type(waves) is not int or waves < 1:
        raise ValueError("expected at least two edits and positive waves")
    if n == 2:
        return ()
    r = min(waves, (n - 2).bit_length())
    lo, hi = 0, n - 2
    while lo < hi:
        mid = (lo + hi) // 2
        a, b = divmod(mid, r)
        if (a + 1) ** (r - b) * (a + 2) ** b >= n - 1:
            hi = mid
        else:
            lo = mid + 1
    a, b = divmod(lo, r)
    return (a + 1,) * b + (a,) * (r - b)


def ordered(empty, singles, full, observe, *, waves, widths=None):
    """Search ordered prefixes. Optional widths bound readings of sizes 2..n-1."""
    log = _Log(empty, singles, full)
    n = log.n
    bounds = [_number(w) for w in widths] if widths is not None else [0] * (n - 2)
    if len(bounds) != n - 2 or any(w < 0 for w in bounds):
        raise ValueError("expected n-2 nonnegative width bounds")
    costs = [Q(0), Q(0)]
    for w in bounds:
        costs.append(costs[-1] + w)
    low, high = [Q(0)], [Q(0)]
    z = log.data[0]
    for j in range(n):
        x = log.data[1 << j]
        low.append(low[-1] + x.lo - z.hi)
        high.append(high[-1] + x.hi - z.lo)

    def score(pair):
        a, b = pair
        left = log.data[(1 << a) - 1]
        right = log.data[(1 << b) - 1]
        pos = right.lo - left.hi - (high[b] - high[a])
        neg = left.lo - right.hi + (low[b] - low[a])
        return max(pos, neg) - (costs[b - 1] - costs[a])

    a, b = 1, n
    slack = score((a, b)) if widths is not None or n == 2 else None
    candidates = []
    for budget in schedule(n, waves):
        if b == a + 1:
            break
        parts = min(b - a, budget + 1)
        points = [a + (b - a) * j // parts for j in range(parts + 1)]
        log.collect(((1 << j) - 1 for j in points[1:-1]), observe)
        if widths is not None:
            for j in points[1:-1]:
                x = log.data[(1 << j) - 1]
                if x.hi - x.lo > bounds[j - 2]:
                    raise ValueError("observed prefix exceeds promised width")
        pairs = list(zip(points, points[1:]))
        candidates.extend(i for i, j in pairs if j == i + 1)
        a, b = max(pairs, key=score)
    if b != a + 1:
        raise ArithmeticError("incomplete prefix search")
    if n == 2:
        candidates.append(1)
    return log.result((((1 << i) - 1, 1 << i) for i in candidates), slack)


def teams(empty, singles, full, observe, randrange, *, trials):
    """Test independent disjoint team assignments in a single wave."""
    if type(trials) is not int or trials < 1:
        raise ValueError("expected a positive trial count")
    log = _Log(empty, singles, full)
    pairs = []
    for _ in range(trials):
        p = q = 0
        for i in range(log.n):
            draw = randrange(4)
            if type(draw) is not int or not 0 <= draw < 4:
                raise ValueError("invalid team draw")
            if draw == 0:
                p |= 1 << i
            elif draw == 1:
                q |= 1 << i
        if p and q:
            pairs.append((p, q))
    log.collect((mask for p, q in pairs for mask in (p, q, p | q)), observe)
    return log.result(pairs)
