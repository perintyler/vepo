"""Price two-wave threshold experiments with shared prefixes. See STAGING.md."""
from dataclasses import dataclass
from math import isqrt


@dataclass(frozen=True)
class Cost:
    probes: int
    shared: int
    restarted: int


@dataclass(frozen=True)
class Trial:
    first: tuple[tuple[int, ...], ...]
    second: tuple[tuple[int, ...], ...]
    values: tuple[int, ...]
    cost: Cost


def _size(n):
    if type(n) is not int or not 1 <= n <= 64:
        raise ValueError("expected 1 to 64 rows")


def _mask(first):
    if type(first) is not tuple:
        raise ValueError("expected a tuple of rows")
    n = len(first)
    _size(n)
    for row in first:
        if (type(row) is not tuple or len(row) > n
                or any(type(j) is not int or not 1 <= j <= n for j in row)
                or tuple(sorted(set(row))) != row):
            raise ValueError("expected increasing distinct thresholds in 1..n")
    return n


def _bounds(lo, hi, mask, probe):
    if any(mask):
        result = probe(mask)
        if type(result) is not tuple or len(result) != len(mask):
            raise ValueError("expected one reply per row")
        for i, (row, bits) in enumerate(zip(mask, result)):
            if (type(bits) is not tuple or len(bits) != len(row)
                    or any(type(x) is not bool for x in bits)):
                raise ValueError("expected aligned Boolean comparisons")
            for j, yes in zip(row, bits):
                if yes:
                    hi[i] = min(hi[i], j)
                else:
                    lo[i] = max(lo[i], j + 1)
    for i in range(1, len(mask)):
        lo[i] = max(lo[i], lo[i - 1])
        hi[-i - 1] = min(hi[-i - 1], hi[-i])
    if any(a > b for a, b in zip(lo, hi)):
        raise ValueError("inconsistent threshold observations")


def _cost(first, second):
    outer = probes = inner = restarted = 0
    for i, (a, b) in enumerate(zip(first, second)):
        row = a + b
        if row:
            start = len(first) - i
            outer = max(outer, start)
            inner += 1 + max(row)
            probes += len(row)
            restarted += sum(start + j + 2 for j in row)
    return Cost(probes, outer + inner + probes, restarted)


def run(first, probe):
    """Call probe(mask) on each nonempty wave, returning a consistent table."""
    n = _mask(first)
    lo, hi = [1] * n, [n + 1] * n
    _bounds(lo, hi, first, probe)
    second = tuple(tuple(range(a, b)) for a, b in zip(lo, hi))
    _bounds(lo, hi, second, probe)
    if lo != hi:
        raise RuntimeError("incomplete observations")
    return Trial(first, second, tuple(lo), _cost(first, second))


def simulate(first, values):
    """Replay against a known nondecreasing response table."""
    n = _mask(first)
    if (type(values) is not tuple or len(values) != n
            or any(type(x) is not int or not 1 <= x <= n + 1 for x in values)
            or tuple(sorted(values)) != values):
        raise ValueError("expected n nondecreasing values in 1..n+1")
    return run(first, lambda mask: tuple(tuple(v <= j for j in row)
                                         for v, row in zip(values, mask)))


def worst(first):
    """Return a forcing trial for maximum shared actions over all monotone tables."""
    n = _mask(first)
    # Each cell stores a prefix maximum over the last pair of table values,
    # conditional on having already started the outer chain.
    empty = (-1, None)
    previous = [[empty] * (n + 2) for _ in range(n + 2)]
    idle = True
    for i, row in enumerate(first):
        hits = [0]
        for j in range(1, n + 1):
            hits.append(hits[-1] + int(j in row))
        height = row[-1] if row else 0
        current = [[empty] * (n + 2) for _ in range(n + 2)]
        for a in range(1, n + 2):
            for b in range(1, n + 2):
                top = max(current[a-1][b], current[a][b-1], key=lambda x: x[0])
                if a <= b and hits[b-1] == hits[a-1]:
                    score, link = previous[a][b]
                    used = bool(row) or a != b
                    if idle and used and n - i > score:
                        # All skipped rows may take identical lower and upper value 1.
                        score, link = n - i, None
                    if score >= 0:
                        if used:
                            score += 1 + len(row) + b - a + max(height, b - 1 if a < b else 0)
                        if score > top[0]:
                            top = score, (a, link)
                current[a][b] = top
        previous = current
        idle = idle and not row
    value, link = previous[-1][-1]
    reverse = []
    while link is not None:
        a, link = link
        reverse.append(a)
    table = (1,) * (n - len(reverse)) + tuple(reversed(reverse))
    trial = simulate(first, table)
    if trial.cost.shared != value:
        raise RuntimeError("forcing trial disagrees with bound")
    return trial


def choose(n):
    """Compare a fixed menu of first masks and minimize their worst shared work."""
    _size(n)
    full = tuple(range(1, n + 1))
    gap = max(2, isqrt(n))
    grid = tuple(full if i % gap == 0 else () for i in range(1, n + 1))
    columns = tuple(tuple(range(gap, n + 1, gap)) for _ in range(n))
    diagonal = tuple(full if i % (3 * gap) == 0 else
                     tuple(range(n - n // 3 + i // 3, n + 1, 3)) if i % 3 == 0 else ()
                     for i in range(1, n + 1))
    return min(map(worst, (((),) * n, grid, columns, diagonal)),
               key=lambda trial: trial.cost.shared)
