"""Exact best guaranteed gain at every independent-edit dimension."""

from dataclasses import dataclass
from heapq import heapify, heappop, heappush

from menus import Menu


@dataclass
class Budget:
    states: int = 0
    labels: int = 0
    candidates: int = 0
    scans: int = 0
    steps: int = 0
    hits: int = 0
    max_states: int = 25_000
    max_labels: int = 150_000
    max_candidates: int = 5_000_000
    max_steps: int = 5_000_000
    max_depth: int = 256

    def step(self, amount=1):
        if self.steps + amount > self.max_steps:
            raise OverflowError("graph traversal limit")
        self.steps += amount

    def charge(self, amount):
        if self.candidates + amount > self.max_candidates:
            raise OverflowError("convolution limit")
        self.candidates += amount


def _bits(x):
    while x:
        bit = x & -x
        yield bit.bit_length() - 1
        x -= bit


def _runs(a):
    """Partition into contiguous pieces with nonincreasing differences."""
    start = 0
    for i in range(2, len(a)):
        if i >= start + 2 and a[i] - a[i - 1] > a[i - 1] - a[i - 2]:
            yield start, i
            start = i
    yield start, len(a)


def _product(a, b, budget):
    """Max-plus convolution. Within each run pair merge marginal gains."""
    p, q = list(_runs(a)), list(_runs(b))
    budget.scans += len(a) + len(b)
    budget.charge(len(a) * len(q) + len(b) * len(p) - len(p) * len(q))
    out = [None] * (len(a) + len(b) - 1)
    for x, end in p:
        for y, stop in q:
            i, j = x, y
            while True:
                v = a[i] + b[j]
                if out[i + j] is None or out[i + j] < v:
                    out[i + j] = v
                if i + 1 == end and j + 1 == stop:
                    break
                if j + 1 == stop or (i + 1 < end and a[i + 1] - a[i] >= b[j + 1] - b[j]):
                    i += 1
                else:
                    j += 1
    return out


def _closure(edges, budget):
    """Condense strongly connected edits and propagate reachability as bitsets."""
    n = len(edges)
    reverse = [0] * n
    for i, row in enumerate(edges):
        budget.step(row.bit_count())
        for j in _bits(row):
            reverse[j] |= 1 << i

    # Iterative DFS with explicit finish events. A child is marked only
    # on entry, since a previous sibling may reach it first.
    done = 0
    finish = []
    for start in range(n):
        if done >> start & 1:
            continue
        stack = [start]
        while stack:
            budget.step()
            v = stack.pop()
            if v < 0:
                finish.append(~v)
            elif not done >> v & 1:
                done |= 1 << v
                stack.append(~v)
                stack.extend(_bits(edges[v] & ~done))

    groups = []
    remaining = (1 << n) - 1
    for root in reversed(finish):
        if not remaining >> root & 1:
            continue
        group = 0
        pending = 1 << root
        while pending:
            budget.step()
            bit = pending & -pending
            group |= bit
            remaining ^= bit
            pending = (pending | reverse[bit.bit_length() - 1]) & remaining
        groups.append(group)

    def propagate(sequence, adjacency):
        reach = [0] * n
        for group in sequence:
            targets = 0
            for v in _bits(group):
                targets |= adjacency[v]
            targets &= ~group
            budget.step(group.bit_count() + targets.bit_count())
            closure = group
            for v in _bits(targets):
                closure |= reach[v]
            for v in _bits(group):
                reach[v] = closure
        return reach

    return propagate(reversed(groups), edges), propagate(groups, reverse)


def _reach(n, clauses, budget):
    edges = [0] * n
    triples = []
    for count, clause in enumerate(clauses, 1):
        if count > 10_000:
            raise OverflowError("clause limit")
        c = tuple(clause)
        if (len(c) not in (2, 3) or any(type(v) is not int or not 1 <= abs(v) <= n for v in c)
                or len(set(map(abs, c))) != len(c) or not min(c) < 0 < max(c)):
            raise ValueError("expected mixed clause on distinct variables")
        if len(c) == 2:
            edges[-min(c) - 1] |= 1 << (max(c) - 1)
        else:
            triples.append(c)

    up, down = _closure(edges, budget)
    for c in triples:
        if not any(up[-x - 1] >> (y - 1) & 1 for x in c if x < 0 for y in c if y > 0):
            raise ValueError("ternary not certified by binary reachability")
    return up, down


def frontier(gains, clauses, *, anchor=None, on=0, off=0, budget=None):
    """One Menu per exact dimension. Infeasible pins give an empty tuple.

    Supports pure implications and any additional mixed ternaries already
    entailed by the binary clauses. Other ternaries raise ValueError.
    For each dimension prefer highest minimum gain, then least (high, low).
    The returned menus have credit zero.
    """
    g = tuple(gains)
    n = len(g)
    if n > 2000 or any(type(v) is not int for v in g):
        raise ValueError("expected at most 2000 integer gains")
    if budget is None:
        budget = Budget()
    if any(type(x) is not int or x < 0 or x >> n for x in (on, off)) or on & off:
        raise ValueError("invalid fixed masks")
    if anchor is not None and (type(anchor) is not int or anchor < 0 or anchor >> n):
        raise ValueError("invalid anchor")
    up, down = _reach(n, clauses, budget)
    near = [a | b for a, b in zip(up, down)]
    fixed, banned = 0, 0
    for i in _bits(on):
        fixed |= up[i]
    for i in _bits(off):
        banned |= down[i]
    if fixed & banned:
        return ()
    if anchor is not None and (fixed & ~anchor or banned & anchor
                               or any(up[i] & ~anchor for i in _bits(anchor))):
        return ()

    # Encode score, then negative (high, low), in one exact integer.
    # Subproblems own disjoint bits, so their encodings add without carries.
    scale = 1 << (2 * n)
    memo = {0: [0]}

    def contribution(ones, free):
        value = sum(g[k] for k in _bits(ones))
        if free:
            value += min(0, g[free.bit_length() - 1])
        return value * scale - (((ones | free) << n) | ones)

    def combine(parts, depth):
        heap = []
        for i, part in enumerate(parts):
            row = solve(part, depth + 1)
            heap.append((len(row), i, row))
        heapify(heap)
        serial = len(heap)
        while len(heap) > 1:
            a = heappop(heap)[2]
            b = heappop(heap)[2]
            row = _product(a, b, budget)
            heappush(heap, (len(row), serial, row))
            serial += 1
        return heap[0][2]

    def solve(rem, depth):
        if rem in memo:
            budget.hits += 1
            return memo[rem]
        if depth > budget.max_depth or budget.states >= budget.max_states:
            raise OverflowError("residual graph limit")
        budget.states += 1
        parts = []
        todo = rem
        while todo:
            component = 0
            pending = todo & -todo
            while pending:
                budget.step()
                bit = pending & -pending
                component |= bit
                pending = (pending | near[bit.bit_length() - 1]) & todo & ~component
            parts.append(component)
            todo ^= component
        if len(parts) > 1:
            row = combine(parts, depth)
        else:
            budget.step(rem.bit_count())
            i = max(_bits(rem), key=lambda k: (near[k] & rem).bit_count())
            u, d = up[i] & rem, down[i] & rem
            bit = 1 << i
            cases = [(u, 0, 0), (0, d, 0)]
            if u & d == bit:
                cases.append((u ^ bit, d ^ bit, bit))
            row = []
            for yes, no, free in cases:
                if anchor is not None and (yes & ~anchor or no & anchor):
                    continue
                budget.step(yes.bit_count())
                gain = contribution(yes, free)
                child = solve(rem & ~(yes | no | free), depth + 1)
                for k, v in enumerate(child, int(bool(free))):
                    if k == len(row):
                        row.append(v + gain)
                    elif row[k] < v + gain:
                        row[k] = v + gain
        if budget.labels + len(row) > budget.max_labels:
            raise OverflowError("frontier storage limit")
        budget.labels += len(row)
        memo[rem] = row
        return row

    result = []
    start = contribution(fixed, 0)
    for k, value in enumerate(solve(((1 << n) - 1) & ~(fixed | banned), 0)):
        loss, packed = divmod(-value - start, scale)
        high, low = divmod(packed, 1 << n)
        if (low & ~high or (low ^ high).bit_count() != k
                or (result and result[-1].guaranteed < -loss)):
            raise ArithmeticError("invalid menu frontier")
        result.append(Menu(low, high, -loss, -loss))
    return tuple(result)


def at_least(profile, minimum):
    """Largest dimension meeting a score floor in a frontier, or None."""
    if type(minimum) is not int:
        raise ValueError("integer minimum required")
    lo, hi = 0, len(profile)
    while lo < hi:
        mid = (lo + hi) // 2
        if profile[mid].guaranteed >= minimum:
            lo = mid + 1
        else:
            hi = mid
    return profile[lo - 1] if lo else None
