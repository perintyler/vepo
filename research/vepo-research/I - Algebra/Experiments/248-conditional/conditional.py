"""Prefix-conditioned simulation bounds for weighted ancestry routes."""
from floors import starts
from opspan import Label
from progress import _bits


def predict(start, state, future, keys, files, weights, floor):
    """Project a particular prefix forward by minima at joins."""
    data = {start: ({}, state.span)}
    release = {}
    for e in _bits(future[start]):
        i, j = keys[e]
        arrival, h = data[i]
        row = arrival.copy()
        lo = max(state.times.get(e, 0), floor[e],
                 max((arrival.get(f, 0) for f in files[e]), default=0))
        release[e] = lo
        end = lo+weights[i, j]
        for f in files[e]:
            row[f] = end
        bound = max(h, end)
        if j in data:
            old, prior = data[j]
            bound = min(prior, bound)
            row = {f: min(row[f], old[f]) for f in old.keys() & row.keys()}
        data[j] = row, bound
    return release, data[max(data)][1]


def frontier(parents, masks, weights, target, *, trim=True, limit=100000, tests=1000000, lookahead=2000000, incumbents=()):
    """Return exact nondominated pairs with witnesses. Supply complete vertex paths excluding -1."""
    if target < 0:
        raise ValueError("negative support")
    n = len(parents)
    outgoing = {i: [] for i in range(-1, n)}
    keys = []
    for j, row in enumerate(parents):
        for i in row:
            if not -1 <= i < j or masks[i, j] < 0 or weights[i, j] < 0:
                raise ValueError("invalid arc")
            if not masks[i, j] & ~target:
                outgoing[i].append((j, len(keys)))
                keys.append((i, j))
    def evaluate(path):
        path = tuple(path)
        previous = -1
        seen = work = height = 0
        times = {}
        for j in path:
            if type(j) is not int or not 0 <= j < n or previous not in parents[j]:
                raise ValueError("invalid route")
            edge = previous, j
            files = tuple(_bits(masks[edge]))
            end = max((times.get(f, 0) for f in files), default=0)+weights[edge]
            for f in files:
                times[f] = end
            work += weights[edge]
            height = max(height, end)
            previous = j
            seen |= masks[edge]
        if previous != n-1 or seen != target:
            raise ValueError("infeasible incumbent")
        return Label(0, work, height, {}, path)

    incumbents = tuple(map(evaluate, incumbents))
    future = {n-1: 0}
    must = {n-1: 0}
    may = {n-1: 0}
    tail = {}
    hits = {}
    for i in reversed(range(-1, n-1)):
        choices = [(j, e) for j, e in outgoing[i] if j in future]
        if not choices:
            continue
        may[i] = future[i] = 0
        must[i] = target
        for j, e in choices:
            m = masks[i, j]
            hits[e] = tuple(f for f in _bits(future[j]) if masks[keys[f]] & m)
            tail[e] = weights[i, j]+max((tail[f] for f in hits[e]), default=0)
            must[i] &= m | must[j]
            may[i] |= m | may[j]
            future[i] |= 1 << e | future[j]
    if -1 not in future or target & ~may[-1]:
        return [], (0,)*6
    moves = comparisons = peak = entries = erased = 0
    floor = starts(keys, masks, weights)
    files = [tuple(_bits(masks[e])) for e in keys]
    spent = 0
    bounds = {}

    def dominates(vertex, s, t):
        nonlocal spent
        if s.work > t.work or s.missing & ~t.missing:
            return False
        if s.covers(t):
            return True
        if t.path not in bounds:
            spent += future[vertex].bit_count()
            if spent > lookahead:
                raise OverflowError(("lookahead", moves, comparisons, peak, vertex))
            bounds[t.path] = predict(vertex, t, future, keys, files, weights, floor)
        release, span = bounds[t.path]
        return s.span <= span and all(v <= release[f] or v+tail[f] <= span
                                      for f, v in s.times.items())

    remaining = {n-1: 0}
    for i in reversed(range(-1, n-1)):
        if i in future:
            remaining[i] = min(weights[i, j]+remaining[j] for j, e in outgoing[i] if j in future)

    def redundant(j, new):
        nonlocal spent
        for inc in incumbents:
            low = new.work+remaining[j]
            if low < inc.work:
                continue
            if new.path not in bounds:
                spent += future[j].bit_count()
                if spent > lookahead:
                    raise OverflowError(("lookahead", moves, comparisons, peak, j))
                bounds[new.path] = predict(j, new, future, keys, files, weights, floor)
            h = bounds[new.path][1]
            if h >= inc.span and (low > inc.work or h > inc.span):
                return True
        return False

    pending = {-1: [Label(target & ~must[-1], 0, 0, {}, ())]}
    for i in range(-1, n-1):
        for s in pending.pop(i, []):
            bounds.pop(s.path, None)
            for j, e in outgoing[i]:
                if j not in future:
                    continue
                moves += 1
                if moves > limit:
                    raise OverflowError("transitions")
                missing = s.missing & ~(masks[i, j] | must[j])
                if missing & ~may[j]:
                    continue
                end = max(s.times.get(e, 0), floor[e])+weights[i, j]
                h = max(s.span, end)
                times = {f: v for f, v in s.times.items() if future[j] >> f & 1}
                if end:
                    for f in hits[e]:
                        times[f] = max(times.get(f, 0), end)
                before = len(times)
                times = {f: v for f, v in times.items()
                         if v > floor[f] and (not trim or v+tail[f] > h)}
                erased += before-len(times)
                entries += len(times)
                new = Label(missing, s.work+weights[i, j], h, times, s.path+(j,))
                if redundant(j, new):
                    bounds.pop(new.path, None)
                    continue
                row = pending.setdefault(j, [])
                comparisons += 2*len(row)
                if comparisons > tests:
                    raise OverflowError(("comparisons", moves, spent, peak, j))
                if any(dominates(j, t, new) for t in row):
                    bounds.pop(new.path, None)
                    continue
                keep = []
                for t in row:
                    if dominates(j, new, t):
                        bounds.pop(t.path, None)
                    else:
                        keep.append(t)
                row[:] = keep
                row.append(new)
                peak = max(peak, len(row))
    return (sorted(pending.get(n-1, []), key=lambda z: z.work),
            (moves, comparisons, peak, entries, erased, spent))
