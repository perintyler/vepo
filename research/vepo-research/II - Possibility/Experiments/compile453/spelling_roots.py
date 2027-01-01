"""Conservative first-position elimination by polynomial inequalities."""

from collections import Counter

from spelling_cost import bits, subsets


def polynomial(terms, work):
    """Subset inversion, with variables denoting enabled optional keys."""
    out = Counter()
    for mask, costs in terms:
        row = costs.copy()
        for bit in bits(mask):
            work.charge("differences", len(row)//2)
            for x in subsets(mask ^ bit):
                row[x | bit] -= row[x]
        out.update(row)
    return {m: v for m, v in out.items() if v}


def nonnegative(poly, work, budget):
    """True is a proof. A negative witness or effort cutoff returns False."""
    if budget[0] == 0:
        return False
    budget[0] -= 1
    work.charge("poly_visits", len(poly))
    constant = poly.get(0, 0)
    if constant < 0 or sum(poly.values()) < 0:
        return False
    if constant + sum(v for v in poly.values() if v < 0) >= 0:
        return True
    # Only variables in terms of opposite signs can stop all negative
    # terms being simultaneously active while positive terms are off.
    neg = pos = 0
    for mask, v in poly.items():
        if v < 0:
            neg |= mask
        elif v:
            pos |= mask
    if not neg & pos:
        return False
    b = (neg & pos) & -(neg & pos)
    low = {m: v for m, v in poly.items() if not m & b}
    if not nonnegative(low, work, budget):
        return False
    high = low.copy()
    for m, v in poly.items():
        if m & b:
            high[m ^ b] = high.get(m ^ b, 0) + v
    return nonnegative(high, work, budget)


def retain(table, work):
    """Keep the earliest minimizer for every assignment, possibly also others."""
    costs = [polynomial(terms, work) for terms in table.roots]
    order = sorted(range(table.n), key=lambda i: (costs[i].get(0, 0), i))
    live = set(order)
    for i in order:
        for j in order:
            if j == i or j not in live:
                continue
            work.charge("comparisons", 1)
            diff = costs[i].copy()
            for m, v in costs[j].items():
                diff[m] = diff.get(m, 0) - v
            # A later competitor needs a strict improvement.
            diff[0] = diff.get(0, 0) - int(j > i)
            if nonnegative(diff, work, [128]):
                live.remove(i)
                break
    return sorted(live)
