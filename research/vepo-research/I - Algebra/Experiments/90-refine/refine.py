"""Universal change of schema for private word plans."""

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Failure:
    settings: tuple
    # Binary source with a single 1 here, or all zeros for length conflict.
    slot: int | None


@dataclass(frozen=True)
class Transport:
    size: int
    output_size: int
    # (source, destination, width), sorted by destination
    pieces: tuple

    def apply(self, data):
        if len(data) != self.size:
            raise ValueError('source size')
        return tuple(x for a, _, w in self.pieces for x in data[a:a + w])

    def then(self, other):
        """Compose transports with the same intermediate schema."""
        if self.output_size != other.size:
            raise ValueError('intermediate size')
        starts = [b for _, b, _ in self.pieces]
        result = []
        for x, y, w in other.pieces:
            j = bisect_right(starts, x) - 1
            while w:
                a, b, length = self.pieces[j]
                d = min(w, b + length - x)
                result.append((a + x - b, y, d))
                w -= d
                x += d
                y += d
                j += 1
        return _transport(self.size, result)


def _transport(size, pieces):
    runs = []
    cursor = 0
    for a, b, w in sorted(pieces, key=lambda e: e[1]):
        assert cursor == b and w > 0
        if runs and runs[-1][0] + runs[-1][2] == a:
            x, y, d = runs.pop()
            runs.append((x, y, d + w))
        else:
            runs.append((a, b, w))
        cursor += w
    return Transport(size, cursor, tuple(runs))


def normal(plan):
    """Collapse each maximal run of the same name, and adjacent literals."""
    result = []
    for stage in plan:
        g = tuple(stage)
        if len(g) not in (1, 3):
            raise ValueError('invalid stage')
        lengths = g if len(g) == 1 else g[1:]
        if any(type(d) is not int or d < 0 for d in lengths):
            raise ValueError('invalid length')
        if not any(lengths):
            continue
        if result and len(g) == len(result[-1]) and (len(g) == 1 or g[0] == result[-1][0]):
            h = result.pop()
            g = (g[0] + h[0],) if len(g) == 1 else (g[0], g[1] + h[1], g[2] + h[2])
        result.append(g)
    return tuple(result)


@dataclass(frozen=True)
class _Block:
    start: int
    width: int
    guard: tuple | None
    slopes: dict


def _layout(plan):
    blocks = []
    base = n = 0
    slopes = Counter()
    for g in plan:
        fixed = len(g) == 1
        for bit, w in enumerate(g if fixed else g[1:]):
            if w:
                guard = None if fixed else (g[0], bit)
                blocks.append(_Block(n, w, guard, dict(slopes)))
                n += w
        base += g[0] if fixed else g[1]
        if not fixed:
            slopes[g[0]] += g[2] - g[1]
    return blocks, base, slopes, n


def _prepare(first, second):
    p, q = tuple(map(tuple, first)), tuple(map(tuple, second))
    normal(p)
    normal(q)
    a, z, s, n = _layout(p)
    b, y, t, _ = _layout(q)
    names = frozenset(s.keys() | t.keys())
    if z != y:
        return Failure((frozenset(),), None)
    for i in (*s, *t):
        if s[i] != t[i]:
            return Failure((frozenset([i]),), None)
    return a, b, n, names


def _matches(a, b, bit):
    def visible(blocks):
        return (block for block in blocks if not block.guard or block.guard[1] == bit)
    left, right = visible(a), visible(b)
    m = n = 0
    while True:
        if not m:
            p = next(left, None)
            if p is None:
                return
            m = p.width
        if not n:
            q = next(right)
            n = q.width
        w = min(m, n)
        yield p, p.start + p.width - m, q, q.start + q.width - n, w
        m -= w
        n -= w


def _different(p, q):
    return {i for i in p.slopes.keys() | q.slopes.keys()
            if p.slopes.get(i, 0) != q.slopes.get(i, 0)}


def refine(first, second):
    """Return the unique transport from first to second, or a tiny obstruction."""
    data = _prepare(first, second)
    if isinstance(data, Failure):
        return data
    a, b, n, names = data
    pieces = []
    for bit in (0, 1):
        start = names if bit else frozenset()
        for p, src, q, dst, w in _matches(a, b, bit):
            if bit and q.guard is None:
                continue
            if p.guard and p.guard != q.guard:
                change = p.guard[0]
            else:
                diff = _different(p, q)
                if q.guard:
                    diff.discard(q.guard[0])
                if not diff:
                    pieces.append((src, dst, w))
                    continue
                change = next(iter(diff))
            return Failure((start, start ^ {change}), src)
    return _transport(n, pieces)


def join(first, second):
    """Least common refinement in normal form, or None for no common upper."""
    p = normal(first)
    q = normal(second)
    data = _prepare(p, q)
    if isinstance(data, Failure):
        return None
    left, right, _, _ = data
    requests = defaultdict(list)
    for bit in (0, 1):
        for x, a, y, _, w in _matches(left, right, bit):
            if x.guard:
                continue
            if y.guard:
                name = y.guard[0]
            else:
                diff = _different(x, y)
                if not diff:
                    continue
                if len(diff) > 1:
                    return None
                name = next(iter(diff))
            requests[x.start].append((a, a + w, name))
    result = []
    cursor = 0
    for g in p:
        if len(g) == 3 or not requests[cursor]:
            result.append(g)
        else:
            events = defaultdict(Counter)
            end = cursor + g[0]
            for a, b, name in requests[cursor]:
                events[a][name] += 1
                events[b][name] -= 1
            active = Counter()
            start = cursor
            for stop in sorted(events.keys() | {end}):
                if start < stop:
                    if len(active) > 1:
                        return None
                    w = stop - start
                    result.append((next(iter(active)), w, w) if active else (w,))
                active.update(events[stop])
                active = +active
                start = stop
        cursor += g[0] if len(g) == 1 else g[1] + g[2]
    candidate = normal(result)
    if isinstance(refine(q, candidate), Failure):
        return None
    return candidate


def _zip_run(name, left, right):
    # Identical slots between the same two forced literals remain guarded.
    edges = defaultdict(lambda: [0, 0])
    for bit, arm in enumerate((left, right)):
        pairs = 0
        for same, width in arm:
            if same:
                edges[pairs][bit] += width
            else:
                pairs += width
        if not bit:
            count = pairs
        elif count != pairs:
            return None
    result = []
    last = 0
    for rank in sorted(edges):
        if rank > last:
            result.append((rank - last,))
        result.append((name, *edges[rank]))
        last = rank
    if count > last:
        result.append((count - last,))
    return result


def meet(first, second):
    """Greatest common coarsening in normal form, or None if none exists."""
    p, q = normal(first), normal(second)
    data = _prepare(p, q)
    if isinstance(data, Failure):
        return None
    left, right, _, _ = data
    arms = defaultdict(list)
    for bit in (0, 1):
        for x, _, y, _, w in _matches(left, right, bit):
            if x.guard:
                same = x.guard == y.guard and not (_different(x, y) - {x.guard[0]})
                arms[x.start].append((same, w))
    result = []
    cursor = 0
    for g in p:
        if len(g) == 1:
            cursor += g[0]
            result.append(g)
        else:
            name, a, b = g
            runs = _zip_run(name, arms[cursor] if a else (), arms[cursor + a] if b else ())
            if runs is None:
                return None
            result.extend(runs)
            cursor += a + b
    candidate = normal(result)
    if isinstance(refine(candidate, q), Failure):
        return None
    return candidate
