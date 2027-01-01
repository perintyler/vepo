"""Minimize tracked resources while preserving every route's overlap order."""
from progress import _bits


def covers(parents, masks, *, limit=500000, tests=2000000):
    """Map every possible Hasse pair to its file intersection, plus search counts."""
    sink = len(parents)-1
    out = {i: [] for i in range(-1, sink+1)}
    reached = {-1}
    for j, row in enumerate(parents):
        for i in row:
            if not -1 <= i < j or masks[i, j] < 0:
                raise ValueError("invalid edge")
            if i in reached:
                out[i].append(j)
                reached.add(j)
    future = {sink: 0}
    for i in reversed(range(-1, sink)):
        out[i] = [j for j in out[i] if j in future]
        for j in out[i]:
            future[i] = future.get(i, 0) | masks[i, j] | future[j]

    result = {}
    peak = steps = charged = 0
    for a, row in out.items():
        for b in row:
            m = masks[a, b]
            if not m & future[b]:
                continue
            pending = {b: [0]}
            for i in range(b, sink):
                for seen in pending.pop(i, ()):
                    for j in out[i]:
                        steps += 1
                        if steps > limit:
                            raise OverflowError("steps")
                        n = masks[i, j]
                        if n & m and not n & seen:
                            result[(a, b), (i, j)] = n & m
                        new = (seen | n if n & (m | seen) else seen) & future[j]
                        if not (m & ~new & future[j]):
                            continue
                        group = pending.setdefault(j, [])
                        charged += 2*len(group)
                        if charged > tests:
                            raise OverflowError("antichain")
                        if any(not t & ~new for t in group):
                            continue
                        group[:] = [t for t in group if t & ~new]
                        group.append(new)
                        peak = max(peak, len(group))
    return result, (steps, charged, peak)


def minimum(sets, *, limit=100000):
    """Minimum-cardinality transversal, deterministic ties."""
    todo = set(sets)
    if any(m <= 0 for m in todo):
        raise ValueError("empty or invalid requirement")
    small = []
    for m in sorted(todo, key=lambda x: (x.bit_count(), x)):
        if not any(not u & ~m for u in small):
            small.append(m)
    forced = sum(m for m in small if m.bit_count() == 1)
    seen = {}

    def visit(row):
        if not row:
            return 0
        if row not in seen:
            if len(seen) >= limit:
                raise OverflowError("branches")
            seen[row] = None
            opts = []
            for bit in _bits(row[0]):
                b = 1 << bit
                opts.append(b | visit(tuple(m for m in row if not m & b)))
            seen[row] = min(opts, key=lambda x: (x.bit_count(), x))
        return seen[row]

    best = forced | visit(tuple(m for m in small if not m & forced))
    return best, (len(small), forced.bit_count(), len(seen))
