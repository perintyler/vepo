"""Exact upper certificates for correlated failure on a fixed ancestry plan."""
from fractions import Fraction
from math import prod


def _tree(parents, survival, order):
    if (type(parents) is not tuple or not 1 <= len(parents) <= 256
            or type(survival) is not Fraction or not 0 < survival < 1
            or survival.denominator.bit_length() > 64 or type(order) is not int):
        raise ValueError("expected a bounded parent vector, exact survival and integer order")
    depth = [0]
    for i, parent in enumerate(parents, 1):
        if type(parent) is not int or not 0 <= parent < i:
            raise ValueError("parents must precede children")
        depth.append(depth[parent] + 1)
    leaves = sorted(set(range(1, len(depth))).difference(parents))
    if (len(leaves) > 64 or len({depth[i] for i in leaves}) != 1
            or not 1 <= order <= min(10, len(leaves))):
        raise ValueError("expected equal depths, at most 64 leaves and a feasible order")
    return leaves


def _joint(parents, survival, leaves):
    # Common denominator d**edges. Keep only outcomes with the chosen leaf hit.
    a, d = survival.numerator, survival.denominator
    for leaf in leaves:
        required = set()
        while leaf:
            required.add(leaf)
            leaf = parents[leaf - 1]
        bags = [None] * (len(parents) + 1)
        for i in range(len(parents), 0, -1):
            sub = bags[i] or [0, 1]
            branch = [a * x for x in sub]
            if i not in required:
                branch[0] += (d - a) * sum(sub)
            j = parents[i - 1]
            if bags[j] is None:
                bags[j] = branch
            else:
                prior = bags[j]
                merged = [0] * (len(prior) + len(branch) - 1)
                for r, x in enumerate(prior):
                    for s, y in enumerate(branch):
                        merged[r + s] += x * y
                bags[j] = merged
        yield bags[0][1:]


def verify(parents, survival, order, rows):
    """Return a failure upper bound. Row i lists g_i(1),...,g_i(n) in leaf order."""
    leaves = _tree(parents, survival, order)
    n = len(leaves)
    if type(rows) is not tuple or len(rows) != n:
        raise ValueError("one row required per leaf")
    for row in rows:
        if (type(row) is not tuple or len(row) != n
                or any(type(x) is not Fraction or x.denominator.bit_length() > 4096
                       or x.numerator.bit_length() > 4096 for x in row)):
            raise ValueError("expected a square table of bounded fractions")
        diff = row
        for _ in range(order):
            diff = [b - a for a, b in zip(diff, diff[1:])]
        if any(diff):
            raise ValueError("polynomial degree exceeds available information")
    for c, col in enumerate(zip(*rows), 1):
        if sum(sorted(col, reverse=True)[:c]) > 1:
            raise ValueError("some hit subset violates the pointwise bound")
    gain = sum(x * w for row, hist in zip(rows, _joint(parents, survival, leaves))
               for x, w in zip(row, hist))
    return min(Fraction(1), 1 - gain / survival.denominator ** len(parents))


def _improve(weights, ceiling, row, limit):
    # Tight evaluations form a basis. Relax one equality along its Lagrange
    # polynomial until another constraint binds, keeping the whole row feasible.
    tight = [j for j, (x, b) in enumerate(zip(row, ceiling)) if x == b]
    k, left = limit
    if len(tight) < k:
        return row
    nodes = tight[:k]
    while left:
        for i in nodes:
            other = [b for b in nodes if b != i]
            den = prod(i - b for b in other)
            line = [prod(j - b for b in other) for j in range(len(row))]
            if den * sum(w * y for w, y in zip(weights, line)) < 0:
                break
        else:
            break
        step, enters = min(((ceiling[j] - row[j]) * Fraction(-den, y), j)
                           for j, y in enumerate(line) if den * y < 0)
        row = tuple(x - step * Fraction(y, den) for x, y in zip(row, line))
        nodes = sorted(other + [enters])
        left -= 1
    return row


def certify(parents, survival, order):
    """Construct feasible rows by a common count fit and one coordinate sweep."""
    leaves = _tree(parents, survival, order)
    n = len(leaves)
    hist = list(_joint(parents, survival, leaves))
    roots = list(range(1, order + 1))
    if order % 2:
        roots[-1] = n
    ceiling = tuple(Fraction(1, c) for c in range(1, n + 1))
    row = tuple((1 - prod(Fraction(r - c, r) for r in roots)) / c
                for c in range(1, n + 1))
    common = _improve(list(map(sum, zip(*hist))), ceiling, row, (order, 256))
    rows = [common] * n
    for i, weights in enumerate(hist):
        other = rows[:i] + rows[i + 1:]
        cap = [1 - sum(sorted((r[j] for r in other), reverse=True)[:j])
               for j in range(n)]
        candidate = _improve(weights, cap, rows[i], (order, 32))
        if all(max(x.numerator.bit_length(), x.denominator.bit_length()) <= 4096
               for x in candidate):
            rows[i] = candidate
    return tuple(rows)
