"""Lower bounds for uniform distances on a cube of independent target bits."""

from collections import Counter, deque
from math import comb

from atomic_groups import union
from paired_costs import Costs, ZERO, shift
from products import bits


class Signs(Costs):
    """Use only the low bit of each level for an independent fair sign."""

    def _direct(self, upper, lower):
        return ZERO

    def envelope(self, patterns):
        # Minimize negative reward. The first option may have positive cost.
        root = None
        for mask, fee in patterns:
            term = (fee, 0)
            for j in reversed(list(bits(mask))):
                a, b = shift(term, -1), shift(term, 1)
                term = self._make(j.bit_length() - 1, [a, b, a, b])
            # Fixing the unused high bit on the second operand has no effect.
            root = term if root is None else self.relax(root, term, 1, 0, 0)
        return root

    def compare(self, omit, include):
        """Return total omitted reward and the distribution of inclusion gains."""
        cells = Counter({(omit[1], include[1], omit[0] - include[0]): 1})
        baseline = -omit[0] * (1 << self.size)
        for i in range(self.size):
            following = Counter()
            for (t, u, delta), count in cells.items():
                self.work.charge("joint", 2)
                for j in range(2):
                    a, v = self._child(t, i, j)
                    b, w = self._child(u, i, j)
                    following[v, w, delta + a - b] += count
                    baseline -= a * count * (1 << (self.size - i - 1))
                    if len(following) + len(cells) > 250_000:
                        raise OverflowError("sign table limit")
            cells = following
        return baseline, {delta: m for (_, _, delta), m in cells.items()}, self.size


def outcomes(shared, local, work):
    """Shortest fee to each pair of disjoint last-zero and last-one sets."""
    actions = (shared,) + local
    dist = {(0, 0, False): 0}
    pending = deque(dist)
    while pending:
        off, on, used = pending.popleft()
        work.charge("extensions", len(actions))
        for i, (mask, value) in enumerate(actions):
            if not i and used:
                continue
            seen = used or i == 0
            if value:
                key = off & ~mask, on | mask, seen
            else:
                key = off | mask, on & ~mask, seen
            if key not in dist:
                if len(dist) >= 175_000:
                    raise OverflowError("last-write limit")
                dist[key] = dist[off, on, used] + 1
                pending.append(key)
    return dist


def piece(shared, local, work):
    if not local:
        n = shared[0].bit_count()
        return 0, {2*i - n: comb(n, i) for i in range(n + 1)}, n
    dist = outcomes(shared, local, work)
    # Put signs affecting the same set of outcomes next to each other.
    incidence = Counter()
    for v in (0, 1):
        for b in bits(union(state[v] for state in dist)):
            work.charge("incidence", len(dist))
            key = sum(1 << i for i, state in enumerate(dist) if state[v] & b)
            incidence[key] += 1
    masks = [0] * len(dist)
    n = 0
    for key, count in sorted(incidence.items(), key=lambda item: item[1]):
        for b in bits(key):
            masks[b.bit_length() - 1] |= ((1 << count) - 1) << n
        n += count
    if n > 384:
        raise OverflowError("sign dimension limit")
    diagram = Signs({1 << i: 0 for i in range(n)}, work)
    roots = []
    for flag in (False, True):
        # When present the shared action is free locally.
        terms = [(mask, cost - flag) for mask, (state, cost) in zip(masks, dist.items())
                 if state[2] == flag]
        roots.append(diagram.envelope(sorted(terms, key=lambda item: item[1])))
    return diagram.compare(*roots)


def components(rows, work):
    todo = union(mask for mask, _ in rows)
    while todo:
        region = todo & -todo
        while True:
            before = region
            work.charge("connect", len(rows))
            for mask, _ in rows:
                if mask & region:
                    region |= mask
            if before == region:
                break
        yield region
        todo ^= region


def normalize(shared, rows):
    """Reuse parts that differ only by a permutation of the coordinates."""
    mask, value = shared
    active = mask | union(r for r, _ in rows)
    columns = sorted((tuple(i for i, (r, _) in enumerate(rows) if r & b), bool(mask & b))
                     for b in bits(active))
    hub = sum(1 << j for j, (_, yes) in enumerate(columns) if yes)
    local = tuple((sum(1 << j for j, (col, _) in enumerate(columns) if i in col), v)
                  for i, (_, v) in enumerate(rows))
    return (hub, value), local


def gain(rows, memo, work):
    """Upper bound on mean edits saved, returned as numerator and log2 denominator."""
    if not rows:
        return 0, 0
    if len(rows) == 2 and rows[0][0] == rows[1][0]:
        # Both signs overwrite everything in the same support. Only the
        # last can matter. The two augmented sums are independent, so
        # square the cumulative binomial count to obtain their maximum.
        n = rows[0][0].bit_count()
        work.charge("opposites", n + 1)
        cumulative = total = 0
        for j in range(n + 1):
            previous = cumulative
            cumulative += comb(n, j)
            total += max(0, 2*j - n - 1) * (cumulative**2 - previous**2)
        return total, 2 * n
    hub, value = max(rows, key=lambda item: item[0].bit_count())
    rest = [row for row in rows if row != (hub, value)]
    parts = []
    for region in components(rest, work):
        local = [(r, v) for r, v in rest if r & region]
        work.charge("relabel", len(local) * region.bit_count())
        key = normalize((hub & region, value), local)
        if key not in memo:
            work.charge("pieces", 1, 20_000)
            memo[key] = piece(*key, work)
        parts.append(memo[key])
    free = hub & ~union(r for r, _ in rest)
    if free:
        parts.append(piece((free, value), (), work))

    baseline = n = 0
    gains = {0: 1}
    for base, dist, width in parts:
        baseline = (baseline << width) + (base << n)
        n += width
        work.charge("convolution", len(dist) * len(gains))
        combined = Counter()
        for i, a in gains.items():
            for j, b in dist.items():
                combined[i+j] += a*b
        gains = combined
    if sum(gains.values()) != 1 << n:
        raise ArithmeticError("inconsistent sign count")
    # Pay for the shared action once if the aggregate improvement exceeds one.
    return baseline + sum((i-1)*v for i, v in gains.items() if i > 1), n
