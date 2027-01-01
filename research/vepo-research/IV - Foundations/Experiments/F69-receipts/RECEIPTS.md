# Verify a departure from additive edit costs

Use stable scalar measurements on a family of compatible changes. A mask selects changes by bit position. The caller supplies measurements of the empty set, each individual edit in order, and the entire set. Each further batch requests a tuple of masks. Return one measurement per mask in order. Stop on missing or invalid observations.

```python
from receipts import Band, ordered

# A fixed extra cost of 7 occurs when changes 0 and 4 coexist.
def measure(batch):
    for mask in batch:
        yield 10 + mask.bit_count() + 7 * ((mask & 17) == 17)

result = ordered(10, [11] * 8, 25, measure, waves=2, widths=[0] * 6)
assert result.witness.right == 16
assert result.witness.effect == Band(7, 7)
assert len(result.batches) <= 2
```

Use integers, fractions.Fraction or Band(lo, hi) with exact rational endpoints. Bands must enclose the values of the same underlying function simultaneously. Independent marginal confidence intervals alone cannot justify a deterministic certificate. A witnessed interaction between disjoint masks P and Q means the following quantity is strictly positive or strictly negative throughout its computed band.

    cost(P | Q) − cost(P) − cost(Q) + cost(0)

Here | is bitwise union. A receipt concerns these two sets. It does not identify the underlying pair of edits or the cause of the cost. Each result retains the supplied and additional readings, the extra batches and an optional witness. A missing witness is inconclusive.

## Ordered search

For m ≥ 2 changes, ordered tests adjacent prefixes against the added singleton. The extra calls fit schedule(m, waves). If the full cost differs from the additive prediction, exact readings always yield a witness. Cancellation can hide interactions in the aggregate.

Optional widths give guaranteed upper bounds on the **full interval widths** of future prefix readings in order of size 2 through m−1. A violation stops the search. Compute the grand discrepancy by subtracting all singleton costs from the full cost and adding m−1 copies of the baseline. If its band excludes zero, take the distance to zero and subtract all future width bounds. This is the reported slack. For a band containing zero the signed distance is nonpositive. Positive slack guarantees a witness. Without width promises the planner still searches, with slack unavailable if new prefixes are needed.

## Unordered teams

Call teams(empty, singles, full, observe, randrange, trials=t) to make up to 3t extra requests in a single batch. Give independent uniform draws in range(4) for the probability guarantee. Each change joins the left team with probability 1/4, the right with probability 1/4, or neither otherwise. Previously measured masks are reused. Only disjoint nonempty teams are compared.

For a fixed exact cost with a nonzero multilinear term of order 2 through k and no term of higher order, one trial succeeds with probability at least 2^(−k−1). A random two-way coloring splits a fixed interacting set with probability at least half. Retaining each member independently with probability half then tests a nonzero multilinear discrepancy of degree at most k. At least one assignment to the variables of a highest-order term works for each assignment outside it. Interval readings preserve the validity of returned witnesses, with no general success probability under uncertainty.
