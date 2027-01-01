"""Exact small-budget decision via projected longest paths and triangular obstructions."""
from itertools import permutations
from typing import NamedTuple

from consider import generators


class Answer(NamedTuple):
    jumps: tuple | None
    states: int
    checks: int
    exact: bool


def projection(down, first):
    """Matrix indices -2 and -1 are common start and finish."""
    n = len(down)
    if first < 0 or first >> n or any(first >> i & 1 and c & ~first
                                      for i, c in enumerate(down)):
        raise ValueError("producer set must be an ideal")
    pred = [[] for _ in down]
    cross = []
    for i, j in generators(tuple(down)):
        pred[j].append(i)
        if first >> i & 1 and not first >> j & 1:
            cross.append((i, j))
    ports = sorted({x for e in cross for x in e})
    idx = {x: i for i, x in enumerate(ports)}
    pairs = tuple((idx[i], idx[j]) for i, j in cross)
    seq = sorted(range(n), key=lambda j: down[j].bit_count())
    rows = []
    for source in ports+[None]:
        d = [-1]*n
        for j in seq:
            if j == source:
                d[j] = 0
            else:
                d[j] = max((d[i]+1 for i in pred[j] if d[i] >= 0),
                           default=1 if source is None else -1)
        rows.append(tuple(d[j] for j in ports)+(0 if source is None else -1,
                                                max(d, default=0)))
    rows.append((-1,)*(len(ports)+1)+(0,))
    return ports, pairs, tuple(rows)


def add(d, i, j):
    """Add one strict comparison already checked for cycles."""
    rows = list(d)
    for h, row in enumerate(d):
        if row[i] >= 0:
            rows[h] = tuple(max(x, row[i]+1+y) if y >= 0 else x
                            for x, y in zip(row, d[j]))
    return tuple(rows)


def two(down, first, height, limit=1000, budget=100000):
    return decide(down, first, height, 2, limit, budget)


def decide(down, first, height, k, limit=1000, budget=100000, scans=1000000):
    if k < 0:
        raise ValueError("negative cap")
    ports, pairs, initial = projection(down, first)
    seen = set()
    checks = 0

    def visit(d, jumps):
        nonlocal scans, checks
        if d in seen or d[-2][-1] > height:
            return None
        if len(seen) >= limit:
            raise OverflowError("states")
        seen.add(d)
        if k >= len(pairs):
            return ()
        cache = {}

        def fixes(x, y):
            nonlocal checks
            if (x, y) in cache:
                return cache[x, y]
            choices = set()
            for a, b in pairs:
                checks += 1
                if checks > budget:
                    raise OverflowError("assessments")
                left = d[x][a] < 0
                right = d[b][y] < 0
                if left and (d[a][x] >= 0 or d[-2][x]+1+d[a][-1] > height):
                    continue
                if right and (d[y][b] >= 0 or d[-2][b]+1+d[y][-1] > height):
                    continue
                if left and right and d[-2][x]+2+d[a][b]+d[y][-1] > height:
                    continue
                choices.add((((x, a),) if left else ())+(((b, y),) if right else ()))
            cache[x, y] = choices
            return choices

        choice = None
        for witness in permutations(pairs, k+1):
            scans -= 1
            if scans < 0:
                raise OverflowError("witness tuples")
            if any(d[x][y] >= 0 for r, (x, _) in enumerate(witness) for _, y in witness[:r]):
                continue
            options = set()
            for r, (x, _) in enumerate(witness):
                for _, y in witness[:r]:
                    options.update(fixes(x, y))
            if not options:
                return None
            if choice is None or len(options) < len(choice):
                choice = options
        if choice is None:
            return tuple((ports[i], ports[j]) for i, j in jumps)
        for selected in sorted(choice, key=lambda t: (len(t), t)):
            child = d
            for i, j in selected:
                child = add(child, i, j)
            ans = visit(child, jumps+selected)
            if ans is not None:
                return ans
        return None

    try:
        result = visit(initial, ())
    except OverflowError:
        return Answer(None, len(seen), checks, False)
    return Answer(result, len(seen), checks, True)
