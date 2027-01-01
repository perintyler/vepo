# Choosing paired witnesses before verification

A row of a square panel may have two providers offering a report that there
is at most one discrepancy in the row. Assume at most one provider can be
wrong, even across many reports. When both supply the report, the row cap
is credible. Price each provider once in units equivalent to reading a file.
This model assumes the promised reports can be obtained at those prices.
It does not predict the chance of obtaining them.

`plan` accepts a tuple of nonnegative integer prices and a tuple of row
offers. Each offer is either None or a pair of distinct zero-based provider
indices. A pair may occur on multiple rows. Use up to 32 providers and
1 through 128 rows. Prices can be at most one billion. The optional node
budget ranges from 1 to 1023 and defaults to 31.

```python
from witness_plan import plan

offers = ((0, 1), (0, 2), (0, 3), (0, 4), None)
result = plan((2, 2, 2, 2, 2), offers, budget=63)
assert result.price == 8
assert result.reads == 16
assert result.net == result.upper == 1
```

The result lists proposed providers and row caps. `reads` is the subsequent
worst-case file count for [certify](CERTIFY.md). `net` is the number saved
after paying the team relative to full inspection. `upper` bounds the
best net saving over all teams. Equality proves optimality. A zero net
with positive upper leaves profitability open. `nodes` and `cuts` give
search counts, excluding the cost of acquiring evidence.

The planner never contacts a provider. **Establish the evidence before
passing row caps to the verifier.** Confirm that each named provider actually
supplied its report for this exact immutable panel and its expectations.
Check the joint fault assumption separately. Omit unsupported caps. With
no credible reports use `certify(panel)`.

## Why the bound works

For n rows let B(t) = t(t−1)/2. Protecting t whole rows saves
B(n) − B(n−t) file observations. For any integer a from zero through n−1,
the linear upper bound (n−1−a)t + B(a+1) differs from that saving by
(t−a)(t−a−1)/2. It is exact at a and a+1.

For a fixed slope use a minimum cut to maximize the linear reward less
the price. The product of two selection bits, doubled, equals their sum
minus their absolute difference. This gives weighted nodes and a penalty
for separating the endpoints of each offer. An implication of the finite
capacity bounds is that forcing a provider in or out costs more to violate
than the sum of all ordinary cut costs.

If the maximizing team covers t rows, moving from anchor a to b changes
its linear value by (b−a)((a+b+1)/2−t). This bounds the change in the
optimized value from below. Binary search can therefore discard larger
anchors if t ≤ a and smaller ones otherwise. Retain the current bound
before discarding either half, including on ties.

When the upper bound exceeds the best known profit, branch on including
or excluding one provider and keep the parent bound on both branches.
A node with no undecided provider in any available pair has a fixed row
count and no benefit from further purchases. At a deadline the best known
team and the greatest remaining bound give a valid interval. Worst-case
search size is exponential.
