"""Verify each budget and choose a single context flag per query length."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

from joint_profile import analyze, recover
from spelling_cost import Work
from spelling_source import require


DEPTH = 12
SCALE = 4 << DEPTH


def frontier(gains, steps, work):
    """Prices are indexed by lengths with some positive benefit, in order."""
    require(gains and len(gains) <= 128 and type(steps) is list)
    width = len(next(iter(gains.values())))
    require(0 < width <= 256 and len(steps) <= width)
    rows = []
    for n, r in sorted(gains.items()):
        require(len(r) == width and all(type(x) is int and x >= 0 for x in r))
        if any(r):
            rows.append(r)
    prices = [0] * len(rows)
    top = [0] * len(rows)
    pool = []
    result = [(0, ())]
    for k, (j, delta, changes) in enumerate(steps):
        require(type(j) is int and 0 <= j < width and j not in pool)
        require(type(delta) is int and delta > 0 and len(changes) <= len(rows))
        for i, increase in changes:
            require(type(i) is int and 0 <= i < len(rows))
            require(type(increase) is int and increase > 0)
            prices[i] += increase
        # For any b columns the gain is at most sum(prices) + b * delta.
        work.charge("dual", len(rows) * width)
        require(sum(prices) == sum(top) - k * delta)
        for col in zip(*rows):
            require(sum(max(0, x - p) for x, p in zip(col, prices)) <= delta)
        updated = [max(r[j], y) for r, y in zip(rows, top)]
        require(sum(updated) == sum(top) + delta)
        pool.append(j)
        top = updated
        result.append((sum(top), tuple(pool)))
    require(top == list(map(max, rows)))
    return result


def choose(gains, roots, pool):
    """Map each length to (flag or None, first position off, first position on)."""
    policy = {}
    total = 0
    for n, row in gains.items():
        j = max(pool, key=row.__getitem__, default=None)
        if j is None or not row[j]:
            policy[n] = None, roots[n][0], roots[n][0]
        else:
            total += row[j]
            policy[n] = j, roots[n][2*j+1], roots[n][2*j+2]
    return total, policy


def pinned(work):
    paths, pairs, stable, values = recover()
    base, gains, roots = analyze(pairs, stable, values, work, DEPTH)
    steps = json.loads(Path(__file__).with_name("joint_prices.json").read_bytes())
    curve = frontier(gains, steps, work)
    require(base == Fraction(235302427, 1024))
    require(len(curve) == 28 and curve[-1][0] == 3433 * 512)
    return paths, pairs, stable, values, base, gains, roots, curve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, choices=range(152), metavar="K", default=5)
    args = parser.parse_args()
    work = Work()
    paths, _, _, _, base, gains, roots, curve = pinned(work)
    for target, pool in curve:
        require(choose(gains, roots, pool)[0] == target)
    target, pool = curve[min(args.budget, len(curve)-1)]
    _, plan = choose(gains, roots, pool)
    print(json.dumps({
        "base": str(base),
        "expected": str(base - Fraction(target, SCALE)),
        "pool": {str(j): paths[j] for j in pool},
        "policy": plan,
        "savings": [str(Fraction(x, SCALE)) for x, _ in curve],
        "work": dict(work),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
