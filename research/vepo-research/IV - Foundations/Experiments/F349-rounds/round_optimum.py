"""Exact small deadline optimizer for the two-success gate. See ROUND_OPTIMUM.md."""

from fractions import Fraction
from functools import cache
from itertools import combinations

from round_plan import Schedule, _batches, _levels, _profile, schedule


def optimum(width, counts, *, workers, limit):
    """Minimize empirical risk over all admissible batch policies, width 2..12."""
    if type(width) is not int or not 2 <= width <= 12:
        raise ValueError("expected width in 2..12")
    candidate = schedule(width, counts, workers=workers, limit=limit)
    if candidate.risk == candidate.optimal_sequential_risk or limit == 1:
        return candidate

    weights = [0] * (1 << width)
    for mask, count in counts:
        weights[mask] += count
    full = len(weights) - 1
    bits = tuple(1 << i for i in range(width))

    @cache
    def extend(built, rounds):
        if built == full:
            return 0, ()
        # Every previously added check can parent any member of this layer.
        outside = [v for v in bits if not built & v]
        inside = [v for v in bits if built & v]
        price = {v: min(weights[v | p] for p in inside) for v in outside}
        minimum = max(1, len(outside) - workers * (rounds - 1))
        maximum = min(workers, len(outside))
        best = None
        for size in range(minimum, maximum + 1):
            for group in combinations(outside, size):
                cost = sum(price[v] for v in group)
                if best is not None and cost >= best[0]:
                    continue
                cost += extend(built | sum(group), rounds - 1)[0]
                if best is None or cost < best[0]:
                    best = cost, group
        if best is None:
            raise AssertionError("no feasible next round")
        return best

    # Reverse time starts at the omitted root. It occupies no worker slot.
    offset, root = min((extend(v, limit)[0] - weights[v], v) for v in bits)
    risk = Fraction(sum(weights[v] for v in bits) + offset, sum(weights))
    parent = [None] * width
    built = root
    rounds = limit
    while built != full:
        _, group = extend(built, rounds)
        for v in group:
            p = min((u for u in bits if u & built), key=lambda u: weights[u | v])
            parent[v.bit_length() - 1] = p.bit_length() - 1
        built |= sum(group)
        rounds -= 1
    extend.cache_clear()

    # Compress any unused capacity while preserving the optimal tree.
    _, depth, remaining = _levels(parent)
    shortest, profile = _profile(depth, workers)
    batches = tuple(_batches(parent, depth, remaining, workers))
    if len(batches) != shortest or shortest > limit:
        raise AssertionError("tree failed deadline certificate")
    return Schedule(tuple(parent), batches, risk, candidate.optimal_sequential_risk,
                    candidate.original_rounds, profile)
