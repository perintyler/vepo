"""Optimize flat byte choices subject to a global decision-read limit."""

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass

from ribbon import _edges, _HEADER, _LIMIT, _TEST, _validate, encode


@dataclass(frozen=True)
class Fit:
    blob: bytes
    reads: int
    # Strictly improving (read count, physical bytes) pairs under the cap.
    frontier: tuple


def _windows(cores, k, limit):
    points = []
    x = y = 0
    for name, a, b in cores:
        if min(len(a), len(b)) < k:
            continue
        columns = defaultdict(list)
        for j in range(len(b) - k + 1):
            columns[b[j:j + k]].append(j)
        for i in range(len(a) - k + 1):
            for j in columns.get(a[i:i + k], ()):
                if len(points) >= limit:
                    raise OverflowError('matching window limit exceeded')
                points.append((x + i, y + j, name, i, j))
        x += len(a) + 1
        y += len(b) + 1
    return points


def _choose(a, b):
    return b if a is None or (b is not None and b[0] > a[0]) else a


def _sweep(points, k, extra, limit, work):
    # Coordinates increase across unrelated names. No window can straddle
    # the barrier, so only nonoverlapping transitions connect names.
    ends = sorted(set(y + k for _, y, *_ in points))
    rank = {v: j + 1 for j, v in enumerate(ends)}
    index = {(x, y): t for t, (x, y, *_) in enumerate(points)}
    before = [index.get((x - 1, y - 1)) for x, y, *_ in points]
    insert = [rank[y + k] for _, y, *_ in points]
    query = [bisect_right(ends, y) for _, y, *_ in points]
    prev = []
    best = (0, None)
    result = [(0, 0)]
    for depth in range(1, min(extra, len(points)) + 1):
        if depth * len(points) > limit:
            raise OverflowError('layer limit exceeded')
        tree = [None] * (len(ends) + 1)
        cur = []
        active = 0
        live = False
        for t, (x, y, name, i, j) in enumerate(points):
            while active < len(prev) and points[active][0] + k <= x:
                v = insert[active]
                while v < len(tree):
                    tree[v] = _choose(tree[v], prev[active])
                    v += v & -v
                    work['visits'] += 1
                active += 1
            new = (0, None) if depth == 1 else None
            v = query[t]
            while v:
                new = _choose(new, tree[v])
                v -= v & -v
                work['visits'] += 1
            cont = None if before[t] is None else cur[before[t]]
            state = _choose(cont, new)
            if state is not None:
                score, link = state
                if state is cont:
                    link, _, u, v, _ = link
                else:
                    u, v = i, j
                state = score + 1, (link, name, u, v, i + k - u)
                live = True
                best = _choose(best, state)
            cur.append(state)
        work['layer_points'] += len(points)
        if best[0] > result[-1][1]:
            result.append((depth, best[0]))
        if not live:
            break
        prev = cur
    selected = defaultdict(list)
    link = best[1]
    while link:
        link, name, i, j, n = link
        selected[name].append((i, j, n))
    return result, selected


def fit_blob(plan, max_reads, *, max_matches=200_000, max_points=2_000_000, work=None):
    """Return Fit for independent input names, or None for an infeasible cap.

    Minimize RBN1 size and break ties by fewer reads. All repeated-name
    competitors count. The frontier contains every improvement through
    max_reads. Exhausting computational limits raises OverflowError.
    """
    if any(type(n) is not int or n < 0 for n in (max_reads, max_matches, max_points)):
        raise ValueError('expected nonnegative integer limits')
    if work is None:
        work = Counter()
    source = list(_validate(plan))
    if len({g[0] for g in source if len(g) == 3}) != sum(len(g) == 3 for g in source):
        raise ValueError('expected distinct input names')
    if _HEADER.size + sum(len(g[0]) if len(g) == 1 else
                          _TEST.size + len(g[1]) + len(g[2]) for g in source) >= _LIMIT:
        raise OverflowError('input too large')
    cores = []
    stripped = []
    for g in source:
        if len(g) == 1:
            stripped.append(g)
            continue
        prefix, a, b, suffix = _edges(g[1], g[2])
        stripped.append((prefix,))
        if a or b:
            cores.append((g[0], a, b))
            stripped.append(cores[-1])
        stripped.append((suffix,))
    required = len(cores)
    if required > max_reads:
        return None
    extra = max_reads - required
    k = _TEST.size + 1
    points = _windows(cores, k, max_matches) if extra else []
    work['matches'] += len(points)
    profile, blocks = _sweep(points, k, extra, max_points, work)
    raw = len(encode(stripped))
    frontier = tuple((required + n, raw - gain) for n, gain in profile)
    out = []
    for g in stripped:
        if len(g) == 1:
            out.append(g)
            continue
        name, a, b = g
        i = j = 0
        for u, v, n in reversed(blocks[name]):
            out.append((name, a[i:u], b[j:v]))
            out.append((a[u:u + n],))
            i, j = u + n, v + n
        out.append((name, a[i:], b[j:]))
    blob = encode(out)
    reads, size = frontier[-1]
    assert len(blob) == size
    return Fit(blob, reads, frontier)
