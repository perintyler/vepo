"""Maximum cardinality of fair signed-gain edit families under implications."""

from bisect import bisect_right
from dataclasses import dataclass
from heapq import heapify, heappop, heappush
from itertools import accumulate

from bands import Band, _coefficients, _Meter
from floors import Budget, _bits, _reach


class BalancedMenu:
    """A uniform selection indexed by rank. Use balanced() to construct one."""

    def __init__(self, low, high, controls, gains, minimum, count):
        self.low, self.high = low, high
        self.controls = tuple(controls)
        values = [sum(gains[i] for i in _bits(m)) for m in controls]
        self._worst = low | sum(m for m, x in zip(controls, values) if x < 0)
        floor = sum(gains[i] for i in _bits(self._worst))
        self._index = Band(map(abs, values), minimum - floor)
        if self._index.count != count:
            raise ArithmeticError("inconsistent band size")
        self.count = count

    def decode(self, rank):
        """Select a full edit mask by zero-based rank."""
        return self._worst ^ sum(self.controls[i] for i in _bits(self._index.decode(rank)))

    def encode(self, mask):
        """Find the address of a full edit mask, rejecting nonmembers."""
        if type(mask) is not int or mask < 0 or mask & ~self.high or self.low & ~mask:
            raise ValueError("invalid fixed edits")
        delta = mask ^ self._worst
        local = 0
        for i, m in enumerate(self.controls):
            if m & delta:
                if m & ~delta:
                    raise ValueError("split control")
                local |= 1 << i
        return self._index.encode(local)


def _graph(gains, clauses, off):
    """Condense SCCs, propagate pins, then reduce transitively."""
    n = len(gains)
    work = Budget()
    up, down = _reach(n, clauses, work)
    banned = 0
    for i in _bits(off):
        banned |= down[i]
    parts = []
    for i in range(n):
        group = up[i] & down[i]
        if group & -group == 1 << i and not banned & group:
            parts.append(group)
    reps = [x.bit_length() - 1 for x in parts]
    mask = sum(1 << i for i in reps)
    outgoing = [0] * len(parts)
    incoming = [0] * len(parts)
    for i, v in enumerate(reps):
        work.step(len(reps))
        for j, w in enumerate(reps):
            if v == w or not up[v] >> w & 1:
                continue
            if up[v] & down[w] & mask & ~((1 << w) | (1 << v)):
                continue
            outgoing[i] |= 1 << j
            incoming[j] |= 1 << i
    adj = [u | d for u, d in zip(outgoing, incoming)]
    arcs = adj.copy()
    islands = []
    remaining = 0
    for i, group in enumerate(parts):
        if adj[i]:
            remaining |= 1 << i
        else:
            value = sum(gains[j] for j in _bits(group))
            islands.append((abs(value), group, value))

    def key(i):
        a = adj[i]
        missing = 0
        if a & (a - 1):
            work.step(a.bit_count())
            for j in _bits(a):
                missing += (a & ~adj[j]).bit_count() - 1
        return missing, a.bit_count(), i

    steps = []
    while remaining:
        work.step(remaining.bit_count())
        _, size, v = min(key(i) for i in _bits(remaining))
        if size >= 15:
            raise OverflowError("separator limit")
        rest = adj[v]
        steps.append((v, rest))
        for i in _bits(rest):
            adj[i] = (adj[i] | rest) & ~((1 << v) | (1 << i))
        remaining ^= 1 << v
    return parts, outgoing, incoming, arcs, steps, sorted(islands)


@dataclass(frozen=True, slots=True)
class _Law:
    # best excludes open blocks. groups stores (boundary mask, signed gain).
    best: int = 0
    groups: tuple = ()
    losses: tuple = ()
    low: int = 0
    high: int = 0

    def center(self):
        return 2 * self.best + sum(g for _, g in self.groups) - sum(self.losses)

    def partition(self):
        return tuple(m for m, _ in self.groups)

    def combine(self, other):
        groups = list(self.groups)
        for mask, gain in other.groups:
            keep = []
            for m, g in groups:
                if m & mask:
                    mask |= m
                    gain += g
                else:
                    keep.append((m, g))
            groups = keep + [(mask, gain)]
        return _Law(self.best + other.best, tuple(sorted(groups)),
                    tuple(sorted(self.losses + other.losses)),
                    self.low | other.low, self.high | other.high)

    def forget(self, bit):
        keep = []
        s, w = self.best, self.losses
        for m, g in self.groups:
            if m == bit:
                s += max(g, 0)
                w = tuple(sorted(w + (abs(g),)))
            else:
                keep.append((m & ~bit, g))
        return _Law(s, tuple(sorted(keep)), w, self.low, self.high)


@dataclass(frozen=True, slots=True)
class _Mean:
    # Open gains can be charged immediately in the scalar pass. No loss
    # distribution is needed until the incumbent is reconstructed.
    score: int
    blocks: tuple
    closed: int
    low: int
    high: int

    def combine(self, other):
        blocks = list(self.blocks)
        for mask in other.blocks:
            keep = []
            for m in blocks:
                if m & mask:
                    mask |= m
                else:
                    keep.append(m)
            blocks = keep + [mask]
        return _Mean(self.score + other.score, tuple(sorted(blocks)),
                     self.closed + other.closed, self.low | other.low, self.high | other.high)

    def forget(self, bit):
        blocks = tuple(sorted(m & ~bit for m in self.blocks if m != bit))
        return _Mean(self.score, blocks, self.closed + (bit in self.blocks), self.low, self.high)


@dataclass
class _Pass:
    mean_only: bool = False
    width_only: bool = False
    price: int = 0
    slack: int = 0
    bags: int = 0
    joins: int = 0
    saved: int = 0
    weights: int = 0
    tests: int = 0
    scans: int = 0

    def charge(self, name, limit, n=1):
        x = getattr(self, name) + n
        if x > limit:
            raise OverflowError(name)
        setattr(self, name, x)

    def dominates(self, a, b):
        # Couple matched losses and use the same physical open bits. This
        # improves both orientations even if future edges merge open blocks.
        self.charge("tests", 4_000_000)
        d = a.best - b.best
        if d < 0:
            return False
        self.charge("scans", 30_000_000, len(a.groups) + len(a.losses))
        for (_, x), (_, y) in zip(a.groups, b.groups, strict=True):
            d -= max(0, y - x)
        if d < 0:
            return False
        for x, y in zip(a.losses, b.losses, strict=True):
            if x > y:
                d -= x - y
                if d < 0:
                    return False
        return True

    def add(self, table, law):
        if self.mean_only:
            key = law.blocks, law.closed
            if key not in table:
                self.charge("saved", 250_000)
                self.charge("weights", 8_000_000, len(law.blocks) + 1)
            elif table[key][0].score >= law.score:
                return
            table[key] = [law]
            return
        key = law.partition(), len(law.losses)
        row = table.setdefault(key, [])
        if any(self.dominates(x, law) for x in row):
            return
        self.charge("saved", 250_000)
        self.charge("weights", 8_000_000, len(law.groups) + len(law.losses))
        table[key] = [x for x in row if not self.dominates(law, x)] + [law]

    def finish(self, table):
        rows = [p for row in table.values() for p in row]
        if self.mean_only:
            return rows
        # With the same boundary, replacing a partial solution changes the
        # global potential by exactly the partial difference, even across k.
        scores = {}
        records = []
        for p in rows:
            key = p.partition()
            k = len(p.losses)
            value = k if self.width_only else p.center() + self.price * k
            scores[key] = max(value, scores.get(key, value))
            records.append((key, value, p))
        return [p for key, value, p in records if scores[key] - value <= self.slack]

    def merge(self, factors):
        heap = [(len(x), i, x) for i, x in enumerate(factors)]
        heapify(heap)
        ticket = len(heap)
        while len(heap) > 1:
            left = heappop(heap)[2]
            right = heappop(heap)[2]
            out = {}
            self.charge("joins", 2_000_000, len(left) * len(right))
            for x in left:
                for y in right:
                    self.add(out, x.combine(y))
            rows = self.finish(out)
            heappush(heap, (len(rows), ticket, rows))
            ticket += 1
        return heap[0][2]


def _subsets(x):
    y = x
    while True:
        yield y
        if not y:
            break
        y = (y - 1) & x


def _reduce(gains, graph, work):
    parts, up, down, _, steps, _ = graph
    seq = {v: i for i, (v, _) in enumerate(steps)}
    pending = [[] for _ in parts]
    roots = []
    for v, rest in steps:
        bit = 1 << v
        bag = bit | rest
        group = parts[v]
        score = sum(gains[i] for i in _bits(group))
        table = {}
        children = sorted(pending[v], key=lambda x: sum(map(len, x[1].values())))
        for hi in _subsets(bag):
            for lo in _subsets(hi):
                work.charge("bags", 3_000_000)
                if any((mask & bit and up[v] & rest & ~mask) or
                       (not mask & bit and down[v] & rest & mask) for mask in (hi, lo)):
                    continue
                # Only original edges connect controls. Fill edges only
                # determine the separator containing the remaining neighbors.
                free = hi ^ lo
                block = ((up[v] | down[v] | bit) & free, score)
                init = _Law(score if lo & bit else 0, (block,) if free & bit else (), (),
                            group if lo & bit else 0, group if hi & bit else 0)
                if work.mean_only:
                    init = _Mean(init.center(), init.partition(), 0, init.low, init.high)
                factors = [[init]]
                for sep, child in children:
                    rows = child.get((hi & sep, lo & sep))
                    if not rows:
                        break
                    factors.append(rows)
                else:
                    row = table.setdefault((hi & rest, lo & rest), {})
                    for x in work.merge(factors):
                        work.add(row, x.forget(bit))
        pending[v] = []
        if rest:
            parent = min(_bits(rest), key=seq.get)
            pending[parent].append((rest, {k: work.finish(x) for k, x in table.items()}))
        else:
            roots.append(work.finish(table[0, 0]))
    if roots:
        return work.merge(roots)
    return [_Mean(0, (), 0, 0, 0)] if work.mean_only else [_Law()]

class _Islands:
    """Independent components need only a sorted chain of free prefixes."""

    def __init__(self, islands):
        self.costs = tuple(x for x, _, _ in islands)
        self.sums = list(accumulate(self.costs, initial=0))
        self.best = sum(max(0, v) for _, _, v in islands)
        fixed = sum(m for _, m, v in islands if v > 0)
        self.low = [fixed]
        self.high = [fixed]
        for _, m, _ in islands:
            self.low.append(self.low[-1] & ~m)
            self.high.append(self.high[-1] | m)

    def extend(self, p, j):
        return _Law(p.best + self.best, (), tuple(sorted(p.losses + self.costs[:j])),
                    p.low | self.low[j], p.high | self.high[j])

    def profile(self, core):
        if len(core) * len(self.sums) > 2_000_000:
            raise OverflowError("mean profile limit")
        result = {}
        for p in core:
            base = p.score + 2 * self.best
            for j, loss in enumerate(self.sums):
                k = p.closed + j
                if k not in result or result[k][0] < base - loss:
                    result[k] = base - loss, p, j
        return [result[k] for k in range(len(result))]


def _potential(curve, threshold, required):
    # Max of affine functions is convex. Search integer prices only.
    def gap(price):
        return max(v + (i - required) * price
                   for i, (v, _, _) in enumerate(curve)) - 2 * threshold

    low, high = 0, curve[0][0] - curve[-1][0] + 1
    while low < high:
        mid = (low + high) // 2
        if gap(mid) <= gap(mid + 1):
            high = mid
        else:
            low = mid + 1
    return low, gap(low)


def _count(p, threshold, meter):
    slack = p.best - threshold
    total = sum(p.losses)
    if 2 * slack < total:
        return 0
    if slack >= total:
        return 1 << len(p.losses)
    # End tails are disjoint and have equal counts.
    work = _Meter()
    if meter.updates + len(set(p.losses) - {0}) * (total // 2) > 8_000_000:
        raise OverflowError("aggregate polynomial limit")
    coeff = _coefficients(p.losses, work)
    meter.updates += work.updates
    return (1 << len(p.losses)) - 2 * sum(coeff[:total - slack])


def _improve(gains, graph, islands, curve, threshold, count, winner, meter):
    required = count.bit_length()
    if required >= len(curve):
        return count, winner
    if required == len(curve) - 1:
        work = _Pass(width_only=True)
    else:
        price, slack = _potential(curve, threshold, required)
        if slack < 0:
            return count, winner
        work = _Pass(price=price, slack=slack)
    pending = {}
    for p in _reduce(gains, graph, work):
        room = p.center() + 2 * (islands.best - threshold)
        j = bisect_right(islands.sums, room) - 1
        k = len(p.losses) + j
        if j >= 0 and k >= required:
            pending.setdefault(k, []).append((j, p))
    for size in range(max(pending, default=-1), required - 1, -1):
        if 1 << size <= count:
            break
        choices = {}
        for j, p in pending.pop(size, ()):
            work.charge("joins", 2_000_000)
            work.add(choices, islands.extend(p, j))
            if j and size > required:
                pending.setdefault(size - 1, []).append((j - 1, p))
        for p in choices.get(((), size), ()):
            n = _count(p, threshold, meter)
            if n > count:
                count, winner = n, p
    return count, winner


def _controls(graph, free):
    parts, _, _, arcs, _, _ = graph
    remaining = sum(1 << i for i, m in enumerate(parts) if m & free)
    result = []
    while remaining:
        todo = remaining & -remaining
        block = 0
        while todo:
            bit = todo & -todo
            i = bit.bit_length() - 1
            block |= parts[i]
            remaining ^= bit
            todo = (todo | arcs[i]) & remaining
        result.append(block)
    if sum(result) != free:
        raise ArithmeticError("invalid varying SCCs")
    return result


def _recover(p, j, islands, graph, gains):
    low, high = p.low | islands.low[j], p.high | islands.high[j]
    controls = _controls(graph, low ^ high)
    values = [sum(gains[i] for i in _bits(m)) for m in controls]
    best = sum(gains[i] for i in _bits(low)) + sum(max(0, v) for v in values)
    return _Law(best, (), tuple(sorted(map(abs, values))), low, high)


def balanced(gains, clauses, minimum, *, off=0):
    """Maximize the number of distinct masks with every varying bit half on.

    Each member must satisfy the implications, exclude the bits in off, and
    have total gain at least minimum. Clauses use signed one-based literals as
    in floors.frontier. Additional ternaries need a binary reachability proof.
    Return None for infeasibility. OverflowError means no answer is certified.
    """
    gains = tuple(gains)
    n = len(gains)
    if n > 2000 or any(type(v) is not int or v.bit_length() > 64 for v in gains):
        raise ValueError("expected at most 2000 integer gains of at most 64 magnitude bits")
    if type(minimum) is not int or type(off) is not int or off < 0 or off >> n:
        raise ValueError("invalid minimum or exclusion mask")
    graph = _graph(gains, clauses, off)
    islands = _Islands(graph[-1])
    curve = islands.profile(_reduce(gains, graph, _Pass(mean_only=True)))
    if curve[0][0] < 2 * minimum:
        return None
    # A mean at the floor may straddle a lattice gap. Start with an actual
    # certified family, falling back to the best single point when necessary.
    _, p, j = next(entry for entry in reversed(curve) if entry[0] >= 2 * minimum)
    winner = _recover(p, j, islands, graph, gains)
    meter = _Meter()
    count = _count(winner, minimum, meter)
    if not count:
        _, p, j = curve[0]
        winner = _recover(p, j, islands, graph, gains)
        count = 1
    count, winner = _improve(gains, graph, islands, curve, minimum, count, winner, meter)
    controls = _controls(graph, winner.low ^ winner.high)
    return BalancedMenu(winner.low, winner.high, controls, gains, minimum, count)
