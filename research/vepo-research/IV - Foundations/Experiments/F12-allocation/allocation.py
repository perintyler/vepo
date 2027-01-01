"""Select sequential test portfolios and trade verification rounds for value."""
from collections import deque

from capacity import bits


def _insert(blocks, item, independent):
    """Shortest augmenting path in a union of truncated matroids."""
    parent = {item: None}
    queue = deque([item])
    while queue:
        x = queue.popleft()
        for i, block in enumerate(blocks):
            if x & block:
                continue
            cap = 1 << (len(blocks) - i - 1)
            if block.bit_count() < cap and independent(block | x):
                blocks[i] |= x
                while parent[x] is not None:
                    prev, j = parent[x]
                    blocks[j] = (blocks[j] ^ x) | prev
                    x = prev
                return True
            for y in bits(block):
                if y not in parent and independent((block ^ y) | x):
                    parent[y] = (x, i)
                    queue.append(y)
    return False


def sequential(values, budget, independent, available=None):
    """Exact nonnegative weighted selection for matroid-legal OR tests.

    independent(mask) must implement a matroid independence oracle.
    Return one mask per sequential slot on the all-clean branch.
    """
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid budget")
    if available is None:
        available = (1 << len(values)) - 1
    if type(available) is not int or not 0 <= available < 1 << len(values):
        raise ValueError("invalid availability")
    if any(not w >= 0 for w in values):
        raise ValueError("expected nonnegative values")
    blocks = [0] * budget
    for i in sorted(range(len(values)), key=lambda j: -values[j]):
        if (available >> i) & 1 and values[i]:
            _insert(blocks, 1 << i, independent)
    return tuple(blocks)


def value(pool, values):
    return sum(values[x.bit_length() - 1] for x in bits(pool))


def _two_waves(blocks, values, widths):
    """Best schedule when every probe stays inside a single input block."""
    ordered = [sorted(bits(m), key=lambda x: -values[x.bit_length() - 1]) for m in blocks]
    prefix = []
    for row in ordered:
        sums = [0]
        for x in row:
            sums.append(sums[-1] + values[x.bit_length() - 1])
        prefix.append(sums)

    def capacity(s, t, remaining):
        return ((1 << s) - 1) * (1 << remaining) + (1 << t) - 1

    best = None
    for q, r in widths:
        # Each state records the best value and a witness for exact slot totals.
        dp = {(0, 0): (0, ())}
        for sums in prefix:
            update = {}
            for (used, later), (score, choices) in dp.items():
                for s in range(q - used + 1):
                    for t in range(r - later + 1):
                        count = min(len(sums) - 1, capacity(s, t, r))
                        key = used + s, later + t
                        candidate = score + sums[count]
                        if key not in update or candidate > update[key][0]:
                            update[key] = candidate, choices + ((s, t, count),)
            dp = update
        score, choices = dp[q, r]
        if best is None or score > best[0]:
            best = score, choices, r

    score, choices, r = best
    early, late, pool = [], [], 0
    for row, (s, t, count) in zip(ordered, choices):
        row = row[:count]
        pool |= sum(row)
        cut = min(count, capacity(s, 0, r))
        for i in range(s):
            early.append(sum(x for j, x in enumerate(row[:cut])
                             if ((j >> r) + 1) >> i & 1))
        for i in range(t):
            late.append(sum(x for j, x in enumerate(row[cut:], 1) if j >> i & 1))
    return pool, score, tuple(tuple(wave) for wave in (early, late) if wave)


def compress(blocks, values, rounds):
    """Reduce a valid sequential witness to at most rounds waves.

    Each proposal occurs in just one input block. No matroid required.
    Returns (selected mask, value, waves) compatible with capacity.diagnose.
    Optimizes over a limited family of schedules. See ALLOCATION.md.
    """
    b = len(blocks)
    if type(rounds) is not int or rounds < 1:
        raise ValueError("expected a positive number of waves")
    if any(not w >= 0 for w in values):
        raise ValueError("expected nonnegative values")
    pool = 0
    for i, m in enumerate(blocks):
        if (type(m) is not int or not 0 <= m < 1 << len(values)
                or pool & m or m.bit_count() > 1 << (b - i - 1)):
            raise ValueError("invalid sequential witness")
        pool |= m
    if rounds >= b:
        return pool, value(pool, values), tuple((m,) for m in blocks)

    def score(m):
        return value(m, values)

    def pack(groups):
        used = sum(map(len, groups))
        waves = tuple(groups) + (((0,) * (b - used),) if used < b else ())
        pool = sum(sum(group) for group in groups)
        return pool, score(pool), waves

    widths = [(b, 0)] if rounds == 1 else [(q, b - q) for q in range(1, b + 1)]
    robust = _two_waves(blocks, values, widths)
    if rounds <= 2:
        return robust
    options = [robust]

    # Half of each dyadic interval per family. The earliest included
    # sequential index bounds the cumulative probe count at each wave.
    for side in (0, 1):
        groups = [(blocks[0],)]
        start = 2
        while start <= b:
            half = start // 2
            index = start - 1 + side * half
            group = tuple(blocks[index:index + half])
            if group:
                groups.append(group)
            start *= 2
        selected = sorted(range(len(groups)), key=lambda i: -score(sum(groups[i])))[:rounds - 1]
        options.append(pack([groups[i] for i in sorted(selected)]))
    return max(options, key=lambda o: o[1])


def recruit(values, budget, independent, scenarios, count):
    """Greedy static recruitment for a finite joint availability distribution.

    scenarios contains (nonnegative mass, available mask) pairs. Returns the
    chosen indices in order and unnormalized expected value at each prefix.
    The value of a successful investigation is fixed. Availability is learned
    before selecting the portfolio, independently of the recruitment decision.
    """
    n = len(values)
    if type(count) is not int or not 0 <= count <= n:
        raise ValueError("invalid recruitment count")
    scenarios = tuple(scenarios)
    if any(not mass >= 0 or type(mask) is not int or not 0 <= mask < 1 << n
           for mass, mask in scenarios) or not any(mass for mass, _ in scenarios):
        raise ValueError("invalid scenario distribution")

    def utility(pool):
        return sum(mass * value(sum(sequential(values, budget, independent, pool & mask)),
                                values) for mass, mask in scenarios)

    chosen = 0
    history = []
    for _ in range(count):
        score, negative_index = max((utility(chosen | (1 << j)), -j)
                       for j in range(n) if not (chosen >> j) & 1)
        chosen |= 1 << -negative_index
        history.append((-negative_index, score))
    return history
