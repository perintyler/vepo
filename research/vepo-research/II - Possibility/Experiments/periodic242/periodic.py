"""Bound the optimum for repeated sequences of verified Rust spelling lookups."""

import argparse
import json

from atomic_groups import union
from closure import Work as Flow, _cut
from itinerary import _temporal_cut
from line_edits import read_snapshot
from overlay_menu import Overlay, bill
from products import bits


def _dot(row, mask):
    return sum(row[b.bit_length() - 1] for b in bits(mask))


class Period:
    """The algebraic problem, with gains subtracted from all-old bills."""

    def __init__(self, groups, rows, fee, repeats):
        if type(repeats) is not int or not 3 <= repeats <= 10**18:
            raise ValueError("expected 3 through 10^18 repeats")
        if type(fee) is not int or fee < 0 or not 1 <= len(rows) <= 128:
            raise ValueError("expected 1 to 128 services and a nonnegative integer fee")
        if any(len(r) != len(groups.ids) or any(type(x) is not int for x in r) for r in rows):
            raise ValueError("expected one integer per block")
        self.groups = groups
        self.rows = [list(r) for r in rows]
        self.m = repeats - 2
        self.prices = [fee * unit.bit_count() for unit in groups.units]
        bad = sum(1 << i for i in groups.ids if any(r[i] < 0 for r in rows))
        self.fixed = sum(b for b, pred in groups.pred.items() if not (b | pred) & bad)
        useful = union(b | pred for b, pred in groups.pred.items()
                       if any(r[b.bit_length() - 1] > 0 for r in rows))
        self.free = useful & ~self.fixed
        self.blocks = list(bits(self.free))
        self.offset = sum(_dot(r, self.fixed) for r in rows)

    def propose(self, flow):
        """Require identical middle copies and obtain tentative junction prices."""
        t, d = len(self.rows), len(self.blocks)
        ix = {b: i for i, b in enumerate(self.blocks)}
        edges = 3*t * sum((self.groups.pred[b] & self.free).bit_count() for b in self.blocks)
        pairs = (3*t - 1 + int(self.m > 1)) * d
        if edges + 3*pairs + 3*t*d > 60_000:
            raise OverflowError("period graph limit")
        gains = [factor * row[b.bit_length() - 1] for factor in (1, self.m, 1)
                 for row in self.rows for b in self.blocks]
        rules = [(-j*d - ix[b] - 1, j*d + ix[c] + 1)
                 for j in range(3*t) for b in self.blocks
                 for c in bits(self.groups.pred[b] & self.free)]

        def edge(left, right, count):
            offset = len(gains)
            for i, b in enumerate(self.blocks):
                price = count * self.prices[b.bit_length() - 1]
                x, y = left*d + i, right*d + i
                gains[x] -= price
                gains[y] -= price
                gains.append(2 * price)
                rules.extend([(-len(gains), x + 1), (-len(gains), y + 1)])
            return offset

        for j, factor in enumerate((1, self.m, 1)):
            for i in range(j*t, (j+1)*t - 1):
                edge(i, i+1, factor)
        if self.m > 1:
            edge(2*t - 1, t, self.m - 1)
        joins = [edge(t - 1, t, 1), edge(2*t - 1, 2*t, 1)]
        score, mask, adj, pending = _cut(gains, rules, 0, 0, flow)
        if pending:
            raise ArithmeticError("unresolved implications")
        path = [self.fixed | sum(b for i, b in enumerate(self.blocks) if mask >> (j*d + i) & 1)
                for j in range(3*t)]
        prices = []
        for start in joins:
            vector = []
            for i, block in enumerate(self.blocks):
                price = self.prices[block.bit_length() - 1]
                # Reverse residual capacities record the two implication flows.
                left, right = [adj[b][j][1] for b, _, j in adj[start+i][-2:]]
                if left + right > 2 * price:
                    raise ArithmeticError("invalid conjunction flow")
                vector.append(max(right - price, min(0, price - left)))
            prices.append(vector)
        receipt = dict(path=path, prices=prices)
        if self.evaluate(path) != score + (self.m + 2) * self.offset:
            raise ArithmeticError("quotient score mismatch")
        return receipt

    def evaluate(self, path):
        t = len(self.rows)
        if len(path) != 3*t:
            raise ValueError("expected first, middle and final period")
        for x in path:
            if type(x) is not int or x < 0 or x & ~self.groups.universe:
                raise ValueError("unknown block")
            if any(self.groups.pred[b] & ~x for b in bits(x)):
                raise ValueError("illegal base")
        value = 0
        for j, copies in enumerate((1, self.m, 1)):
            p = path[j*t:(j+1)*t]
            value += copies * sum(_dot(r, x) for r, x in zip(self.rows, p))
            value -= copies * sum(_dot(self.prices, x ^ y) for x, y in zip(p, p[1:]))
            value -= (copies - 1) * _dot(self.prices, p[-1] ^ p[0])
            if j:
                value -= _dot(self.prices, path[j*t - 1] ^ p[0])
        return value

    def verify(self, receipt, flow):
        """Recompute feasible and upper gains without trusting the proposing cut."""
        value = self.evaluate(receipt["path"])
        a, b = receipt["prices"]
        for vector in (a, b):
            if len(vector) != len(self.blocks):
                raise ValueError("wrong price dimension")
            for block, price in zip(self.blocks, vector):
                if type(price) is not int or abs(price) > self.prices[block.bit_length() - 1]:
                    raise ValueError("invalid junction price")

        def upper(scale, incoming, outgoing):
            rows = [[scale*x for x in row] for row in self.rows]
            weights = {}
            for i, block in enumerate(self.blocks):
                j = block.bit_length() - 1
                rows[0][j] += incoming[i]
                rows[-1][j] -= outgoing[i]
                weights[block] = scale * self.prices[j]
            v, _ = _temporal_cut(self.groups, self.free, rows, weights, flow)
            return v + scale * self.offset

        zero = [0] * len(a)
        ends = upper(1, zero, a) + upper(1, b, zero)

        def scaled(j):
            return [(self.m-j)*x + j*y for x, y in zip(a, b)]

        first = upper(self.m, scaled(0), scaled(1))
        last = upper(self.m, scaled(self.m - 1), scaled(self.m))
        # The convex optimum at interpolated prices is below the chord.
        # Round down once after summing since the true optimum is integral.
        ceiling = ends + (first + last) // 2
        if value > ceiling:
            raise ArithmeticError("inconsistent bounds")
        return value, ceiling


def repeated(service, batches, fee, repeats, receipt=None):
    """Construct or independently check a receipt against the given observations."""
    if not 1 <= len(batches) <= 128:
        raise ValueError("expected 1 to 128 batches")
    masks, rows = [], []
    old = 0
    for names in batches:
        wanted = set(names)
        if isinstance(names, str) or len(names) != len(wanted) or not wanted <= service.roots.keys():
            raise ValueError("expected distinct supported names in each batch")
        mask = sum(1 << i for i, name in enumerate(service.roots) if name in wanted)
        masks.append(mask)
        row = [0] * len(service.groups.ids)
        for a, b, price, block in service.terms:
            if block:
                row[block.bit_length() - 1] += price * (bool(mask & a) - bool(mask & b))
        rows.append(row)
        old += bill(service.terms, mask, 0)
    problem = Period(service.groups, rows, fee, repeats)
    flow = Flow()
    if receipt is None:
        receipt = problem.propose(flow)
    gain, limit = problem.verify(receipt, flow)
    cost = repeats * old - gain
    lower = max(0, repeats * old - limit)

    recipes = []
    changes = 0
    overlay = 0
    previous = None
    t = len(masks)
    for j, copies in enumerate((1, repeats - 2, 1)):
        steps = []
        files = []
        for i, mask in enumerate(masks):
            x = receipt["path"][j*t + i]
            files.append(service.check_base(x))
            arms = {p: 2 if mask & (b if x & y else a) else int(bool(x & y))
                    for p, (a, b, _, y) in zip(service.paths, service.terms, strict=True)}
            seen = service.verify(mask, arms)
            price = bill(service.terms, mask, x)
            overlay += copies * price
            steps.append(dict(base=hex(x), overlay_bytes=price, reached=seen.bit_count(),
                              newer=[service.groups.paths[b.bit_length() - 1] for b in bits(files[-1])],
                              overlay=[p for p in service.paths if arms[p] == 2]))
        if previous is not None:
            changes += (previous ^ files[0]).bit_count()
        changes += copies * sum((x ^ y).bit_count() for x, y in zip(files, files[1:]))
        changes += (copies - 1) * (files[0] ^ files[-1]).bit_count()
        previous = files[-1]
        recipes.append(dict(copies=copies, steps=steps))
    if overlay + fee * changes != cost:
        raise ArithmeticError("direct bill mismatch")
    return dict(repeats=repeats, batches=batches, fee=fee, cost=cost, lower=lower,
                gap=cost-lower, exact=cost == lower, overlay_bytes=overlay, changes=changes,
                receipt=receipt, recipes=recipes, free_blocks=list(map(hex, problem.blocks)),
                cuts=flow.subproblems, arc_visits=flow.arc_visits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("old", "new", "target"):
        parser.add_argument(key)
    parser.add_argument("--batch", action="append", nargs="*", required=True)
    parser.add_argument("--fee", type=int, required=True)
    parser.add_argument("--repeats", type=int, required=True)
    args = parser.parse_args()
    refs = [args.old, args.new, args.target]
    service = Overlay(*(read_snapshot(ref) for ref in refs))
    result = repeated(service, args.batch, args.fee, args.repeats)
    print(json.dumps(dict(refs=refs, parser=service.parser, service_work=service.work,
                          **result), sort_keys=True))


if __name__ == "__main__":
    main()
