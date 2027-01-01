"""Plan a batch from iid complete histories. See BATCH_LEARNING.md."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb, isqrt

from certainty import Batch, _gate, plan


@dataclass(frozen=True)
class Recommendation:
    batch: Batch
    smoothing_error: Fraction
    chosen_lower: Fraction
    optimum_upper: Fraction

    @property
    def regret_bound(self):
        return self.optimum_upper - self.chosen_lower


def _sqrt_up(x):
    # Round out to a fixed rational grid, including for very large denominators.
    scale = 1 << 32
    m = x.numerator * scale**2
    return Fraction(1 + isqrt((m - 1) // x.denominator), scale) if m else Fraction(0)


def _upper(q, h, inverse_tail):
    # u >= log(inverse_tail)/h since log(2) < 7/10.
    bits = ((inverse_tail.numerator - 1) // inverse_tail.denominator).bit_length()
    u = Fraction(7 * bits, 10 * h)
    # For p >= q, D(q||p) >= max(2(p-q)^2, (p-q)^2/(2p(1-q))).
    a = u * (1 - q)
    return min(Fraction(1), q + _sqrt_up(u / 2),
               q + a + _sqrt_up(a*a + 2*a*q))


def _empirical(rule, n, columns, h, budget, limit):
    # Use the same rule validation as the independent planner.
    plan(rule, (Fraction(1, 2),) * n, 0)
    count = comb(n, budget)
    if count > limit:
        raise ValueError("batch limit exceeded")
    full = (1 << h) - 1
    work = n

    def compile_node(node):
        nonlocal work
        if type(node) is int:
            return node
        children = tuple(map(compile_node, node[1:]))
        wins = _gate(node[0], len(children))
        work += len(wins) * len(children)
        return children, wins

    root = compile_node(rule)
    if 2 * count * work * ((h + 63) // 64) > 4000000:
        raise ValueError("empirical work limit exceeded")

    def evaluate(node, chosen, missing):
        if type(node) is int:
            return columns[node] if node in chosen else missing
        children, wins = node
        values = [evaluate(c, chosen, missing) for c in children]
        result = 0
        for mask in wins:
            term = full
            for i, bits in enumerate(values):
                if mask >> i & 1:
                    term &= bits
            result |= term
        return result

    best = -1
    for leaves in combinations(range(n), budget):
        chosen = set(leaves)
        yes = evaluate(root, chosen, 0).bit_count()
        no = h - evaluate(root, chosen, full).bit_count()
        if yes + no > best:
            best = yes + no
            batch = Batch(leaves, Fraction(yes, h), Fraction(no, h),
                          Fraction(best, h), count)
    return batch


def learn(rule, width, rows, budget, *, model, delta=Fraction(1, 20),
          epsilon=Fraction(0), limit=100000):
    """Return a batch and joint one-sided bounds at confidence 1 - delta."""
    n = width
    if (type(n) is not int or not 1 <= n <= 64 or type(rows) is not tuple
            or not 1 <= len(rows) <= 65534
            or any(type(x) is not int or not 0 <= x < 1 << n for x in rows)):
        raise ValueError("expected complete bit masks of the stated width")
    if (type(budget) is not int or not 0 <= budget <= n
            or type(limit) is not int or not 1 <= limit <= 100000):
        raise ValueError("invalid budget or limit")
    if (type(delta) is not Fraction or not 0 < delta < 1
            or delta.denominator.bit_length() > 32):
        raise ValueError("delta must be a proper Fraction with 32-bit denominator")
    if type(model) is not str or model not in ("independent", "joint"):
        raise ValueError("model must be independent or joint")
    h = len(rows)
    if model == "independent":
        floor = Fraction(1, (h + 1)**2)
        means = tuple(Fraction(sum(x >> i & 1 for x in rows), h) for i in range(n))
        priors = tuple(max(floor, min(1 - floor, p)) for p in means)
        error = min(Fraction(1), floor * min(budget, sum(p != q for p, q in zip(means, priors))))
        batch = plan(rule, priors, budget, epsilon=epsilon, limit=limit)
    else:
        if type(epsilon) is not Fraction or epsilon:
            raise ValueError("joint mode requires zero pruning")
        columns = tuple(int("".join(str(x >> i & 1) for x in rows), 2)
                        for i in range(n))
        batch = _empirical(rule, n, columns, h, budget, limit)
        error = Fraction(0)

    if budget in (0, n):
        return Recommendation(batch, Fraction(0), batch.probability, batch.probability)
    fail = min(Fraction(1), 1 - batch.probability + error)
    best = min(Fraction(1), batch.upper_bound + error)
    lower = 1 - _upper(fail, h, 2 * comb(n, budget) / delta)
    upper = _upper(best, h, 2 / delta)
    return Recommendation(batch, error, lower, upper)
