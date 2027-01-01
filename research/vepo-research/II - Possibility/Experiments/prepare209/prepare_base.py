"""Certify a starting mixture for uncertain older, newer and uniform demand."""

import argparse
import json
from fractions import Fraction
from functools import cache
from math import comb
from pathlib import Path

from atomic_groups import Groups, union
from bulk_bounds import gain
from edit_routes import replay
from ideal_index import Ideals
from line_edits import read_snapshot
from order_blocks import Work
from products import bits


def prefix(n, limit):
    return sum(comb(n, i) for i in range(min(n, limit) + 1))


def independent(mask, minima, maxima, old, new):
    """Count free antichain assignments within both budgets, retaining one."""
    both = mask & minima & maxima
    bottom = mask & minima & ~maxima
    top = mask & maxima & ~minima
    neutral = mask & ~(minima | maxima)
    k = both.bit_count()
    start = max(0, k - new)
    stop = min(k, old)
    if start > stop:
        return 0, 0
    total = sum(comb(k, t) * prefix(bottom.bit_count(), old - t)
                * prefix(top.bit_count(), new - k + t) for t in range(start, stop + 1))
    return total << neutral.bit_count(), top | sum(list(bits(both))[:start])


class Preparation:
    def __init__(self, groups):
        self.g = groups
        self.work = Work()
        self.index = Ideals(groups, self.work)
        self.size = self.index.size(groups.universe)
        self.minima = sum(b for b, m in groups.pred.items() if not m)
        self.maxima = sum(b for b, m in groups.succ.items() if not m)
        self.adj = {b: groups.pred[b] | groups.succ[b] for b in groups.pred}

    def pivot(self, mask):
        self.work.charge("pivot", mask.bit_count())
        b = max(bits(mask), key=lambda j: (self.adj[j] & mask).bit_count(), default=0)
        return b if b and self.adj[b] & mask else 0

    def endpoints(self):
        @cache
        def count(mask, old, new):
            self.work.charge("counts", 1, 200_000)
            if min(old, new) < 0:
                return 0, 0
            b = self.pivot(mask)
            if not b:
                return independent(mask, self.minima, self.maxima, old, new)
            selected = mask & (b | self.g.pred[b])
            absent = mask & (b | self.g.succ[b])
            a, x = count(mask ^ selected, old - (selected & self.minima).bit_count(), new)
            c, y = count(mask ^ absent, old, new - (absent & self.maxima).bit_count())
            return a + c, (x | selected) if a else y

        # Downward closure extends any feasible projection to the entire order.
        lo = -1
        hi = min(self.minima.bit_count(), self.maxima.bit_count())
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if count(self.minima | self.maxima, mid, mid)[0]:
                hi = mid
            else:
                lo = mid
        number, witness = count(self.g.universe, hi, hi)
        count.cache_clear()
        if not number or self.index.down(witness) != witness:
            raise ArithmeticError("invalid endpoint certificate")
        return hi, number, witness

    def strategy(self, radius):
        """Bound total gain using a threshold on interchangeable extreme groups."""
        best = (0, 0, 0, 0)
        universe = self.g.universe
        for sign, lower, high in ((-1, self.g.pred, self.maxima),
                                  (1, self.g.succ, self.minima)):
            buckets = {}
            for b in bits(high):
                support = lower[b]
                if support:
                    buckets[support] = buckets.get(support, 0) | b
            for support, mask in buckets.items():
                k = mask.bit_count()
                if k <= radius + 1:
                    continue
                extensions = self.index.size(universe & ~(support | mask))
                fee = self.size - (extensions << k)
                action = sign * (support & -support).bit_length()
                for t in range(k):
                    self.work.charge("thresholds", 1)
                    fee += comb(k, t) * extensions
                    benefit = (k - radius) * comb(k - 1, t) * extensions - fee
                    best = max(best, (benefit, action, mask, t))
        return best

    def uniform_lower(self):
        """Sum a lower bound on edit cost over disjoint fair cubes."""
        memo = {}

        @cache
        def visit(mask):
            self.work.charge("splits", 1, 200_000)
            b = self.pivot(mask)
            if b:
                return (visit(mask & ~(b | self.g.pred[b]))
                        + visit(mask & ~(b | self.g.succ[b])))
            self.work.charge("project", 2 * len(self.g.pred))
            rows = sorted({(mask & r, v) for v, table in enumerate((self.g.succ, self.g.pred))
                           for r in table.values() if (mask & r).bit_count() >= 2})
            d = mask.bit_count()
            untouched = d - union(r for r, _ in rows).bit_count()
            numerator, width = gain(rows, memo, self.work)
            return max(Fraction(untouched, 2),
                       Fraction(d, 2) - Fraction(numerator, 1 << width)) * (1 << d)

        result = visit(self.g.universe)
        visit.cache_clear()
        return result

    def certificate(self):
        radius, count, source = self.endpoints()
        universe = self.g.universe
        old = [-b.bit_length() for b in bits(source & self.minima)]
        new = [b.bit_length() for b in bits(self.maxima & ~source)]
        if (replay(self.g, source, old) or replay(self.g, source, new) != universe
                or max(len(old), len(new)) != radius):
            raise ArithmeticError("endpoint word mismatch")
        direct = sum(self.index.size(universe & ~(b | neighbors))
                     for b, neighbors in self.adj.items())
        benefit, action, mask, t = self.strategy(radius)
        uniform = self.uniform_lower()
        bound = (direct - benefit - uniform) / self.size
        if bound < 0:
            raise ArithmeticError("inconsistent uniform bounds")
        certified = bound <= radius
        return dict(legal=self.size, groups=len(self.g.ids), work=self.work,
                    start=self.index.rank(universe, source), mask=source,
                    older=old, newer=new, endpoint_ties=count,
                    threshold=dict(action=action, mask=mask, at_most=t) if action else None,
                    direct_sum=direct, guaranteed_saving=benefit, uniform_lower=str(uniform),
                    uniform_regret_upper=str(bound), regret=[str(radius), str(max(radius, bound))],
                    certified=certified, optimal_count=count if certified else None)


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = json.loads(Path(__file__).with_name("order_pairs.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", choices=pairs, required=True)
    args = parser.parse_args(argv)
    refs = pairs[args.pair]
    g = Groups.compile(*map(read_snapshot, refs))
    result = Preparation(g).certificate()
    print(json.dumps(dict(pair=args.pair, refs=refs, **result), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
