"""Exact feedback search on small menus of measurable edit sets. See PLANNER.md."""
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations

from receipts import Band, Witness


@dataclass(frozen=True)
class Step:
    worst: int | None
    batch: tuple[int, ...] = ()
    witness: Witness | None = None


def _reduce(rows, cancel=()):
    """Basis for the rows in span(rows) that vanish on the specified columns."""
    pivots = {}
    for row in rows:
        for j in (*cancel, *range(len(row))):
            if not row[j]:
                continue
            if j not in pivots:
                pivots[j] = tuple(v / row[j] for v in row)
                break
            row = tuple(v - row[j] * p for v, p in zip(row, pivots[j]))
    return tuple(v for j, v in pivots.items() if j not in cancel)


def plan(costs, unread, *, waves, budget=None):
    """Return a guaranteed next batch, a measured witness or Step(None)."""
    if type(waves) is not int or waves < 0:
        raise ValueError("expected a nonnegative wave limit")
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("expected a nonnegative budget")
    missing = tuple(unread)
    if len(missing) > 8:
        raise ValueError("at most eight unread masks")
    if any(type(m) is not int or m < 0 for m in (*costs, *missing)):
        raise ValueError("expected nonnegative integer masks")
    if len(set(missing)) != len(missing) or set(missing).intersection(costs):
        raise ValueError("unread masks must be distinct and new")
    if any(type(x) not in (int, Fraction) for x in costs.values()):
        raise ValueError("expected exact integer or Fraction readings")
    masks = sorted((*costs, *missing))
    full = masks[-1] if masks else 0
    n = full.bit_length()
    if (n < 2 or full != (1 << n) - 1 or 0 not in costs or full not in costs
            or any(1 << i not in costs for i in range(n))):
        raise ValueError("need the empty set, every singleton and the full set")
    missing = sorted(missing, key=lambda m: (-m.bit_count(), m))
    positions = {m: j for j, m in enumerate(missing)}
    rows = []
    for x, y in combinations(masks[1:], 2):
        if x & y or ((x | y) not in costs and (x | y) not in positions):
            continue
        row = [Fraction(0)] * len(missing) + [Fraction(costs[0])]
        support = 0
        for m, sign in ((x | y, 1), (x, -1), (y, -1)):
            if m in positions:
                j = positions[m]
                row[j] = Fraction(sign)
                support |= 1 << j
            else:
                row[-1] += sign * costs[m]
        if support:
            rows.append((support, tuple(row)))
        elif row[-1]:
            return Step(0, witness=Witness(x, y, Band(row[-1], row[-1])))

    def choices(left, r, b):
        if not r:
            return
        indices = [i for i in range(len(missing)) if left >> i & 1]
        for size in range(1, min(len(indices), b) + 1):
            for batch in combinations(indices, size):
                rest = left ^ sum(1 << i for i in batch)
                child = space(rest, r - 1, b - size)
                yield batch, _reduce(child, batch)

    @cache
    def space(left, r, b):
        # Equations that must hold on every transcript defeating this state.
        terms = [row for support, row in rows if not support & left]
        for _, projected in choices(left, r, b):
            terms.extend(projected)
        return _reduce(terms)

    count = len(missing)
    cap = count if budget is None else min(budget, count)
    left = (1 << count) - 1
    for b in range(1, cap + 1):
        for batch, projected in choices(left, min(waves, b), b):
            # At the root only the constant column survives.
            if projected:
                return Step(b, tuple(missing[i] for i in batch))
    return Step(None)
