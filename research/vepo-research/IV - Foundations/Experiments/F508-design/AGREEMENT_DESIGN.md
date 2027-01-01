# Designing an agreement study

Use `research/foundations` on PYTHONPATH. Each task has a hidden signed mean +x or −x with equal chances, where 0 ≤ x ≤ 1. Replies are conditionally independent signs. The target is the population average of x², the expected product of two replies to the same task. The distribution of x can vary arbitrarily across a population sampled independently. Agreement alone cannot establish correctness.

```python
from fractions import Fraction as F
from agreement_design import agreement_design

plan = agreement_design(4, iterations=32)
assert plan.information > F(5, 3)
assert plan.information <= plan.upper
assert plan.after(1, 0).stop_probability == 0
tie = plan.after(2, 1)
assert 0 < tie.stop_probability < 1
assert plan.after(4, 3).stop_probability == 1
```

## Using the table

Start each task with one reply. After each reply look up `plan.after(total_replies, total_yes)`. Stop with its probability using independent randomness. For a probability a/b, stop if a uniform integer from 0 through b−1 is below a. Record the score **only when stopping**. Otherwise obtain one more reply. Use the same plan and average the final scores over a fixed number of tasks. Scores may be negative or larger than one. Clamping them can introduce bias. The module computes a table and performs no dispatch.

The estimator is exactly unbiased in the stated model. The optimization uses the reference x=0, where every reply is a fair guess. At this reference `expected_replies` gives the mean cost and `information` is the reciprocal of the product of mean cost and score variance. The best possible information for an unbiased rule with that horizon lies between `information` and `upper`. More iterations retain the best pair of bounds found. Performance and cost at other accuracies can differ. This criterion does not replace a worst-case budget or guarantee a narrow confidence interval for any specified population.

## Checking the bounds

The fair probability of each terminal state multiplied by its likelihood polynomial gives its probability at any signed mean. With j yes among t replies the polynomial is (1+z)^j (1−z)^(t−j). Average the two orientations to keep only even terms. The score-weighted polynomial must equal z². The direct tests check this by enumerating paths.

The upper certificate is the vector `dual` with first entry one. At each state multiply its entries by the corresponding coefficients of powers two, four and so on in the polynomial and sum. Square this sum to get the stop reward. Subtract `upper` times t. Backward induction compares this net reward against the average of the two child values. With a forced initial reply the optimum is zero. Cauchy–Schwarz against any unbiased score then bounds information by `upper`.

The offline planner limits the horizon to 2 through 16 and iterations to 1 through 128. It uses exact fractions, so denominator sizes affect cost.
