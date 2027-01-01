# How many investigations should run before a decision?

Use this offline model when each investigation has one true candidate, candidate
lists are independent, and one probe settles whether one candidate is true. Every
probe costs one unit. Success requires identifying **all** true candidates.

```python
from fractions import Fraction
from probe_curve import forecast

plan = forecast(((3, 5), (1, 2, 1)))
assert plan.order == ((0, 1), (1, 1), (1, 0))
assert plan.success[2] == Fraction(3, 4)
assert plan.success[2] < Fraction(13, 16) <= plan.upper[2]
```

Put `research/foundations` on the Python import path. Provide one tuple of positive
integer weights per investigation. Indices refer to the original input order.
Equal weights favor earlier indices. Walk the pairs (investigation, candidate)
in `order`. On a hit record the answer and skip every later pair for that
investigation at no cost. A miss discards the candidate. When time runs out,
guess the first remaining candidate for each unresolved investigation, using
`last` for investigations with no remaining pair.

## Reading the forecast

`success[q]` is the exact probability of joint success with q sequential probes
under that policy. Subtract consecutive entries for the expected value of one
extra probe under unit reward. `upper[q]` bounds the best adaptive policy with
the same budget. The last entry corresponds to full identification. Results are
conditional on the supplied model. This tool does not estimate priors or check
whether actual tests are noiseless.

The policy probes a leading candidate in the investigation with the highest
second-to-first weight ratio. Ties favor lower investigation indices. In the
example it probes the binary choice first. Starting with the other investigation
and adapting the second probe can achieve 13/16 instead.

If `log_concave` is true, every sorted list has nonincreasing consecutive ratios
and the policy is optimal for every budget. Otherwise the bounds may differ.
To see the guarantee, testing a leader first within a chosen list is always
optimal by a label swap. The hit branch has a full budget of remaining probes
for the other lists. No single candidate in the miss branch can yield more
conditional success on them. For nonincreasing ratios, a highest-priority list
stays highest if a different list goes first. Inductively it can go second
in both branches, so swapping those probes puts it first without loss.
Replacing ratios by their suffix maxima increases or preserves every weight
while enforcing the required order. Its optimal mass, divided by the original
total and capped at one, gives the upper curve.

## Scoring without enumerating every outcome

Build the all-miss order. A hit removes a list without changing relative order
among the others. At a particular probe the newly correct candidate is the one
immediately after the tested leader. For each other list with t earlier probes
in the order, form a polynomial. A hit on its j-th probe contributes that
candidate's weight at degree j. The default after t misses contributes its weight
at degree t. Multiply those polynomials and the newly correct weight, shifting by
the number of probes through this one on its own list. Each coefficient counts
newly solved mass by actual cost. Cumulative sums give the complete curve.

The direct implementation uses at most cubic arithmetic work in the total
number of candidates and exact rational arithmetic. Large weights can increase
bit costs. Independent simultaneous batches need a separate analysis.
