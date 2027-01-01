"""Budget-indexed lower bounds on weighted job span. Empty curve means infinity."""
from progress import _bits


def combine(a, b, op):
    """Pointwise min or max of two descending staircases."""
    i = j = 0
    inf = float('inf')
    x = y = last = inf
    out = []
    while i < len(a) or j < len(b):
        u = a[i][0] if i < len(a) else inf
        v = b[j][0] if j < len(b) else inf
        if u <= v:
            x = a[i][1]
            i += 1
        if v <= u:
            y = b[j][1]
            j += 1
        z = op(x, y)
        if z < last:
            out.append((min(u, v), z))
            last = z
    return tuple(out)


def lower(parents, masks, weights, target, *, jobs=True,
          updates=2000000, entries=8000000):
    """Relax missing coverage and minimize coordinates independently at joins."""
    if target < 0:
        raise ValueError("target")
    sink = len(parents)-1
    live = {sink: set()}
    edges = {}
    for j in reversed(range(sink+1)):
        for i in parents[j]:
            e = i, j
            m = masks[e]
            if not -1 <= i < j or m < 0 or weights[e] < 0:
                raise ValueError("edge")
            if m & ~target or j not in live:
                continue
            row = live.setdefault(i, set())
            row.update(live[j])
            touches = (m,) if jobs else tuple(1 << f for f in _bits(m))
            row.update(touches)
            edges[e] = touches
    if -1 not in live:
        return (), (0, 0, 0)
    touched = size = peak = 0

    def merge(a, b, op):
        nonlocal size
        size += len(a)+len(b)
        if size > entries:
            raise OverflowError("curve entries")
        return combine(a, b, op)

    # Negative key for running span, separate from zero-footprint jobs.
    zero = ((0, 0),)
    rows = {-1: dict.fromkeys(live[-1] | {-1}, zero)}
    for j in range(sink+1):
        for i in parents[j]:
            e = i, j
            if e not in edges or i not in rows:
                continue
            prev = rows[i]
            w = weights[e]
            finish = ((prev[-1][0][0], 0),)
            for k in edges[e]:
                finish = merge(finish, prev[k], max)
            finish = tuple((c, h+w) for c, h in finish)
            out = rows.setdefault(j, {})
            for k in live[j] | {-1}:
                touched += 1
                if touched > updates:
                    raise OverflowError("coordinate updates")
                s = prev[k]
                if k == -1 or k & masks[e]:
                    s = merge(s, finish, max)
                size += len(s)
                if size > entries:
                    raise OverflowError("curve entries")
                s = tuple((c+w, h) for c, h in s)
                if k in out:
                    s = merge(s, out[k], min)
                out[k] = s
                peak = max(peak, len(s))
    return rows[sink][-1], (touched, size, peak)


def certify(parents, masks, weights, target, witnesses, **settings):
    """Accept when every breakpoint is attained by an admissible route."""
    curve, stats = lower(parents, masks, weights, target, **settings)
    attained = set()
    for path in witnesses:
        i = -1
        work = span = mask = 0
        last = {}
        for j in path:
            if type(j) is not int or not 0 <= j < len(parents) or i not in parents[j]:
                raise ValueError("path")
            m, w = masks[i, j], weights[i, j]
            h = max((last.get(f, 0) for f in _bits(m)), default=0)+w
            for f in _bits(m):
                last[f] = h
            work += w
            span = max(h, span)
            mask |= m
            i = j
        if i != len(parents)-1 or mask != target:
            raise ValueError("support or endpoint")
        attained.add((work, span))
    return tuple(p for p in curve if p not in attained), stats


def backward(parents, masks, weights):
    """Reverse paths. Swap the original sink with the virtual origin."""
    n = len(parents)
    rows = [[] for _ in parents]
    m = {}
    w = {}
    for j, row in enumerate(parents):
        for i in row:
            a, b = n-2-j, n-2-i
            rows[b].append(a)
            m[a, b] = masks[i, j]
            w[a, b] = weights[i, j]
    return rows, m, w
