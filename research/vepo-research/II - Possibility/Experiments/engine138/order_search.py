"""Find ordered blocks by repairing a lower hull of prefix scores."""

from products import bits


def seed(costs, domain):
    order = []
    x = domain
    while x:
        score = {b: 0 for b in bits(x)}
        costs.work.charge("seed", len(score)+len(costs.old)+len(costs.new))
        for m, v in costs.old.items():
            last = m & x
            if last and not last & (last-1):
                score[last] -= v
        for m, v in costs.new.items():
            if not m & ~x:
                costs.work.charge("seed", m.bit_count())
                for b in bits(m):
                    score[b] += v
        j = min(score, key=lambda b: (score[b], b))
        order.append(j)
        x ^= j
    return order[::-1]


def hull(costs, order):
    points = [(0, 0)]
    x = 0
    for j in order:
        x |= j
        y = costs.cost(x)
        while len(points) >= 2:
            (r, a), (s, b) = points[-2:]
            if (b-a)*(x ^ s).bit_count() <= (y-b)*(s ^ r).bit_count():
                break
            points.pop()
        points.append((x, y))
    return [a ^ b for (a, _), (b, _) in zip(points, points[1:])]


def descend(costs, prefix, block):
    """Cheap search for a subset below the chord before allocating a table."""
    n = block.bit_count()
    start = costs.cost(prefix)
    rise = costs.cost(prefix | block)-start

    def objective(x):
        return n*(costs.cost(prefix | x)-start)-rise*x.bit_count()

    for x in (0, block):
        best = 0
        while True:
            value, j = min((objective(x ^ i), i) for i in bits(block))
            if value >= best:
                break
            best = value
            x ^= j
        if best < 0:
            return x
    return 0


def discover(tables, costs, domain):
    order = seed(costs, domain)
    for _ in range(1000):
        blocks = hull(costs, order)
        prefix = 0
        for block in blocks:
            hit = descend(costs, prefix, block) if block.bit_count() > 10 else 0
            if not hit:
                hit = tables.lookup(costs, prefix, block)[0]
            if hit:
                # Expose the violation as an intermediate prefix. The old hull
                # vertices remain in the order, so its lower hull strictly drops.
                first = prefix | hit
                order.sort(key=lambda j: not j & first)
                costs.work.charge("repairs", 1)
                break
            prefix |= block
        else:
            return blocks
    raise OverflowError("too many lower hull repairs")
