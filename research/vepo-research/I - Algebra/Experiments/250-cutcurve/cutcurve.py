"""Prove a portfolio complete, or return an uncovered feasible route."""
from bisect import bisect_right
from math import inf

from stairs import combine


def at(curve, budget):
    k = bisect_right(curve, (budget, inf))
    return curve[k-1][1] if k else inf


def suffixes(parents, masks, weights, target, limit):
    """Return lower curves for span (-1) and every available prefix footprint."""
    sink = len(parents)-1
    live = {-1: set()}
    out = {i: [] for i in range(-1, sink+1)}
    for j, row in enumerate(parents):
        for i in row:
            m, w = masks[i, j], weights[i, j]
            if not -1 <= i < j or type(w) is not int or w < 0 or m < 0:
                raise ValueError("invalid arc")
            if i in live and not m & ~target:
                out[i].append(j)
                live.setdefault(j, set()).update(live[i])
                live[j].add(m)
    if sink not in live:
        return out, {}, 0
    data = {sink: dict.fromkeys(live[sink] | {-1}, ((0, 0),))}
    count = 0
    for i in reversed(range(-1, sink)):
        for j in out[i]:
            if j not in data:
                continue
            dst = data.setdefault(i, {})
            row = data[j]
            m, w = masks[i, j], weights[i, j]
            end = tuple((c, h+w) for c, h in row[m])
            count += len(end)
            for k in live[i] | {-1}:
                curve = row[k]
                if k == -1 or m & k:
                    count += len(end)+len(curve)
                    curve = combine(end, curve, max)
                count += len(curve)
                curve = tuple((c+w, h) for c, h in curve)
                if k in dst:
                    count += len(curve)+len(dst[k])
                    curve = combine(curve, dst[k], min)
                if count > limit:
                    raise OverflowError("entries")
                dst[k] = curve
    return out, data, count


def advance(i, j, state, masks, weights):
    cost, span, seen, clock = state
    m, w = masks[i, j], weights[i, j]
    end = w+max((h for k, h in clock.items() if m & k), default=0)
    updated = clock.copy()
    if m:
        updated[m] = end
    return cost+w, max(span, end), seen | m, updated


def check(parents, masks, weights, target, paths, *, cross=True,
          limit=50000, probes=4000000, entries=8000000):
    """Return (None, counts) if witnesses cover every value, else a counterexample."""
    if target < 0:
        raise ValueError("support")
    out, suffix, charged = suffixes(parents, masks, weights, target, entries)
    sink = len(parents)-1
    start = 0, 0, 0, {}
    pairs = set()
    for path in paths:
        i, state = -1, start
        for j in path:
            if type(j) is not int or j not in out[i]:
                raise ValueError("invalid route")
            state = advance(i, j, state, masks, weights)
            i = j
        if i != sink or state[2] != target:
            raise ValueError("endpoint or support")
        pairs.add(state[:2])

    corners = []
    height = inf
    for work, h in sorted(pairs):
        if h < height:
            corners.append((work-1, height))
            height = h
    corners.append((inf, height))
    moves = tests = cut = reads = 0

    def counts():
        return moves, tests, cut, reads, charged

    pending = [(-1, (), start, corners)]
    while pending:
        i, path, state, todo = pending.pop()
        if i not in suffix:
            continue
        work, span, seen, clock = state
        row = suffix[i]
        left = []
        for budget, need in todo:
            tests += 1
            if tests > probes:
                raise OverflowError(("probes", counts()))
            rem = budget-work
            if span >= need or at(row[-1], rem) >= need:
                continue
            if cross:
                for m, finish in reversed(clock.items()):
                    reads += 1
                    if reads > probes:
                        raise OverflowError(("cross", counts()))
                    if finish+at(row[m], rem) >= need:
                        break
                else:
                    left.append((budget, need))
            else:
                left.append((budget, need))
        if not left:
            cut += 1
        elif i == sink:
            if seen == target:
                return path, counts()
        else:
            for j in out[i]:
                if j in suffix:
                    moves += 1
                    if moves > limit:
                        raise OverflowError(("moves", counts()))
                    pending.append((j, path+(j,), advance(i, j, state, masks, weights), left))
    return None, counts()
