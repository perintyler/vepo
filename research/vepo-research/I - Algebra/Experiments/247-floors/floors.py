"""Compress weighted route states with lower bounds on future starts."""
from opspan import Label
from progress import _bits


def starts(keys, masks, weights):
    """Componentwise minimum at joins, in target-vertex topological order."""
    arrivals = {-1: {}}
    floor = {}
    for e, (i, j) in enumerate(keys):
        if i not in arrivals:
            continue
        row = arrivals[i].copy()
        touched = list(_bits(masks[i, j]))
        floor[e] = max((row.get(f, 0) for f in touched), default=0)
        end = floor[e]+weights[i, j]
        for f in touched:
            row[f] = end
        if j in arrivals:
            old = arrivals[j]
            row = {f: min(row[f], old[f]) for f in old.keys() & row.keys()}
        arrivals[j] = row
    return floor


def frontier(parents, masks, weights, target, *, trim=True, limit=100000, tests=1000000):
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
        return [], (0,)*5
    moves = comparisons = peak = entries = erased = 0
    floor = starts(keys, masks, weights)
    pending = {-1: [Label(target & ~must[-1], 0, 0, {}, ())]}
    for i in range(-1, n-1):
        for s in pending.pop(i, []):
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
                row = pending.setdefault(j, [])
                comparisons += 2*len(row)
                if comparisons > tests:
                    raise OverflowError("dominance allowance")
                if any(t.covers(new) for t in row):
                    continue
                row[:] = [t for t in row if not new.covers(t)]
                row.append(new)
                peak = max(peak, len(row))
    return (sorted(pending.get(n-1, []), key=lambda z: z.work),
            (moves, comparisons, peak, entries, erased))
