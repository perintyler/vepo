"""Optimize positive packet charges and bound the cost of fixing the donor."""

from collections import Counter
from functools import cache
from math import comb

from order_blocks import Work
from products import bits


class Budget(Work):
    def visit(self, terms):
        self.charge("states", 1, 20_000)
        self.charge("terms", len(terms), 4_000_000)


def bill(terms, batch):
    return sum(price for price, users in terms if batch & users)


def normalized(terms):
    sums = Counter()
    for price, users in terms:
        if users:
            sums[users] += price
    return tuple((price, users) for users, price in sorted(sums.items()) if price)


def components(terms, work):
    """Return disjoint connected sets of roots, excluding isolated ones."""
    groups = []
    for _, users in terms:
        work.charge("intersections", len(groups))
        keep = []
        for group in groups:
            if group & users:
                users |= group
            else:
                keep.append(group)
        groups = keep + [users]
    return groups


def parts(terms, groups, work):
    work.charge("filter", len(terms) * len(groups))
    for group in groups:
        yield group, tuple(t for t in terms if t[1] & group)


def better(x, y):
    """Minimum, tie count and least mask for two disjoint families."""
    if x is None or y[0] < x[0]:
        return y
    if x[0] < y[0]:
        return x
    return x[0], x[1] + y[1], min(x[2], y[2])


def join(left, right, work):
    work.charge("products", len(left) * len(right))
    out = [None] * (len(left) + len(right) - 1)
    for i, (v, count, chosen) in enumerate(left):
        for k, (u, size, mask) in enumerate(right, i):
            out[k] = better(out[k], (v + u, count * size, chosen | mask))
    return out


def ranks(n, charges, work):
    """Bill, number of minimizers and least batch for every cardinality."""
    if not 0 <= n <= 1024 or len(charges) > 450:
        raise OverflowError("packet model too large")
    if any(v <= 0 or not 0 <= h < 1 << n for v, h in charges):
        raise ValueError("expected positive prices on valid query sets")

    @cache
    def solve(roots, terms):
        work.visit(terms)
        size = roots.bit_count()
        work.charge("cells", size + 1, 1_000_000)
        if not terms:
            out = [(0, 1, 0)]
            chosen = 0
            for k, bit in enumerate(bits(roots), 1):
                chosen |= bit
                out.append((0, comb(size, k), chosen))
            return out

        groups = components(terms, work)
        free = roots ^ sum(groups)
        if len(groups) > 1 or free:
            tables = [solve(g, r) for g, r in parts(terms, groups, work)]
            if free:
                tables.append(solve(free, ()))
            tables.sort(key=len)
            out = tables[0]
            for table in tables[1:]:
                out = join(out, table, work)
            return out

        price, users = max(terms, key=lambda t: (t[1].bit_count(), t))
        rest = solve(roots, tuple(t for t in terms if t[1] != users))
        out = [(v + price, count, mask) for v, count, mask in rest]
        if users == roots:
            out[0] = rest[0]
        else:
            # A winning prepaid solution cannot avoid this strictly positive fee.
            restricted = normalized((v, h & ~users) for v, h in terms)
            for k, entry in enumerate(solve(roots ^ users, restricted)):
                out[k] = better(out[k], entry)
        return out

    try:
        return solve((1 << n) - 1, normalized(charges))
    finally:
        solve.cache_clear()


def both_starts(n, left, right):
    """Count distinct optimal batches, even if two starts give the same bill."""
    work = [Budget() for _ in range(3)]
    tables = [ranks(n, r, w) for r, w in zip((left, right, left + right), work)]
    rows = []
    for k, (x, y, z) in enumerate(zip(*tables, strict=True)):
        v, count, mask = better(x, y)
        # A sum of 2v occurs exactly at a common optimum of price v.
        if z[0] == 2 * v:
            count -= z[1]
        if not (mask.bit_count() == k and 0 < count <= comb(n, k)
                and v == min(bill(left, mask), bill(right, mask))):
            raise ValueError("invalid minimum packet plan")
        rows.append((v, count, mask))
    return rows, work


def difference(left, right, work):
    """Find min and max of left minus right on the same arbitrary batch."""
    @cache
    def solve(terms):
        work.visit(terms)
        if not terms:
            return ((0, 0), (0, 0))
        groups = components(terms, work)
        if len(groups) > 1:
            rows = [solve(r) for _, r in parts(terms, groups, work)]
            return tuple((sum(v for v, _ in row), sum(m for _, m in row))
                         for row in zip(*rows, strict=True))
        if all(v > 0 for v, _ in terms) or all(v < 0 for v, _ in terms):
            return tuple(sorted(((0, 0), (sum(v for v, _ in terms), groups[0]))))

        # Signed terms require actual selection. Group identical incidence columns.
        columns = Counter()
        for i, (_, users) in enumerate(terms):
            work.charge("columns", users.bit_count())
            for bit in bits(users):
                columns[bit] |= 1 << i
        bit = max(columns, key=lambda x: columns[x].bit_count())
        same = sum(x for x in columns if columns[x] == columns[bit])
        yes = solve(tuple(t for t in terms if not t[1] & bit))
        no = solve(normalized((v, h & ~same) for v, h in terms))
        paid = bill(terms, bit)
        return tuple(f(no[i], (paid + yes[i][0], yes[i][1] | bit))
                     for i, f in enumerate((min, max)))

    try:
        return solve(normalized(list(left) + [(-v, h) for v, h in right]))
    finally:
        solve.cache_clear()
