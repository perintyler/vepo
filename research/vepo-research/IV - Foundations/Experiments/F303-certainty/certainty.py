"""Choose simultaneous observations for a read-once rule. See CERTAINTY.md."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import prod


@dataclass(frozen=True)
class Batch:
    selected: tuple[int, ...]
    forced_true: Fraction
    forced_false: Fraction
    upper_bound: Fraction
    candidates: int

    @property
    def probability(self):
        return self.forced_true + self.forced_false


def _gate(op, arity):
    size = 1 << arity
    if type(op) is str and op == "all":
        return (size - 1,)
    if type(op) is str and op == "any":
        return tuple(range(1, size))
    if (type(op) is not tuple or not 1 <= len(op) < size
            or any(type(x) is not int or not 0 < x < size for x in op)):
        raise ValueError("use all, any, or nonempty winning masks")
    return tuple(x for x in range(size) if any(x & y == y for y in op))


def _reduce(points, ratio):
    # All points in this table have the same denominator and probe count.
    # Sort by decreasing true mass and discard dominated or unexposed points.
    hull = []
    for u, v, mask in sorted(points, reverse=True):
        if hull and hull[-1][1] >= v:
            continue
        while len(hull) >= 2:
            a, b, _ = hull[-2]
            x, y, _ = hull[-1]
            if (x - a) * (v - y) > (y - b) * (u - x):
                break
            hull.pop()
        hull.append((u, v, mask))

    # Increasing true mass, decreasing false mass. Compare to the most
    # recent retained point so losses cannot accumulate within a table.
    kept = []
    loss = Fraction(1)
    for u, v, mask in reversed(hull):
        if kept and u * ratio.denominator <= kept[-1][0] * ratio.numerator:
            loss = max(loss, Fraction(u, kept[-1][0]))
        else:
            kept.append((u, v, mask))
    return kept, loss


def _combine(wins, children, denominator):
    # Evaluate the gate with every unobserved leaf set first to zero,
    # then to one. Count probability mass on a common integer scale.
    lower = upper = 0
    for outcome in wins:
        lo = hi = 1
        for i, (t, f, d) in enumerate(children):
            if outcome >> i & 1:
                lo *= t
                hi *= d - f
            else:
                lo *= d - t
                hi *= f
        lower += lo
        upper += hi
    return lower, denominator - upper


def plan(rule, priors, budget, *, epsilon=Fraction(0), limit=100000):
    """Maximize the probability of an exact answer after one fixed batch."""
    if (type(priors) is not tuple or not 1 <= len(priors) <= 64
            or any(type(p) is not Fraction or not 0 < p < 1
                   or p.denominator.bit_length() > 32 for p in priors)):
        raise ValueError("expected 1..64 proper Fraction priors with 32-bit denominators")
    n = len(priors)
    if type(budget) is not int or not 0 <= budget <= n:
        raise ValueError("invalid budget")
    if (type(epsilon) is not Fraction or not 0 <= epsilon < 1
            or epsilon.denominator.bit_length() > 32):
        raise ValueError("epsilon must be a Fraction in [0,1) with a 32-bit denominator")
    if type(limit) is not int or not 1 <= limit <= 100000:
        raise ValueError("expected candidate limit in 1..100000")

    seen = set()
    gates = 0

    def validate(node):
        nonlocal gates
        if type(node) is int:
            if not 0 <= node < n or node in seen:
                raise ValueError("invalid or repeated leaf index")
            seen.add(node)
            return
        if type(node) is not tuple or not 3 <= len(node) <= 5 or gates >= n - 1:
            raise ValueError("expected read-once gates with 2..4 children")
        gates += 1
        _gate(node[0], len(node) - 1)
        for child in node[1:]:
            validate(child)

    validate(rule)
    if len(seen) != n:
        raise ValueError("each prior must have one leaf")
    ratio = 1 + epsilon / max(1, gates)
    factor = Fraction(1)
    candidates = 0

    def visit(node):
        nonlocal factor, candidates
        if type(node) is int:
            p = priors[node]
            table = {0: [(0, 0, 0)]}
            if budget:
                table[1] = [(p.numerator, p.denominator - p.numerator, 1 << node)]
            return p.denominator, table

        wins = _gate(node[0], len(node) - 1)
        denoms, tables = zip(*(visit(child) for child in node[1:]))
        denominator = prod(denoms)
        points = {}
        for split in product(*tables):
            k = sum(split)
            if k > budget:
                continue
            options = [t[i] for t, i in zip(tables, split)]
            candidates += prod(map(len, options))
            if candidates > limit:
                raise ValueError("candidate limit exceeded")
            bucket = points.setdefault(k, [])
            for chosen in product(*options):
                children = [(x, y, d) for (x, y, _), d in zip(chosen, denoms)]
                u, v = _combine(wins, children, denominator)
                # Read-once subtrees use disjoint bit positions.
                bucket.append((u, v, sum(row[2] for row in chosen)))

        worst = Fraction(1)
        for k in points:
            points[k], loss = _reduce(points[k], ratio)
            worst = max(worst, loss)
        factor *= worst
        return denominator, points

    d, table = visit(rule)
    t, f, mask = max(table[budget], key=lambda row: row[0] + row[1])
    selected = tuple(i for i in range(n) if mask >> i & 1)
    bound = min(Fraction(1), factor * Fraction(t + f, d))
    return Batch(selected, Fraction(t, d), Fraction(f, d), bound, candidates)
