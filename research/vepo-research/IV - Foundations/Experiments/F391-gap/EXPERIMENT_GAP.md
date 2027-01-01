# What can we lose by replacing a diagnostic?

Use this offline check when deciding whether to reuse a cheaper investigation. Each row is a possible underlying software state. Each column is a reading, with a separate alphabet for each diagnostic. Supply row probabilities as tuples of integers or fractions. The comparison assumes a single reading, a common state model and a downstream decision with reward between zero and one.

```python
from fractions import Fraction
from experiment_gap import experiment_gap, verify_gap

half = Fraction(1, 2)
# Each reading rules out one of three causes. The replacement is silent.
original = ((half, half, 0), (half, 0, half), (0, half, half))
replacement = ((1,),) * 3
proof = experiment_gap(original, replacement)
assert proof.loss == Fraction(1, 3)
verify_gap(original, replacement, proof)
assert experiment_gap(replacement, original).loss == 0
```

The loss is the largest possible drop in optimal expected reward over all priors and finite action menus. In this example guessing the cause loses at most 1/4 for any prior. Choosing two causes to investigate loses 1/3 at uniform prior. An informative diagnostic may have zero loss for a particular workload even when its worst loss is positive.

The proof includes a prior and a reward matrix indexed by state and action attaining the loss. A row-stochastic simulator maps replacement readings to original readings. In every state the simulated distribution is within the reported loss in total variation. Any original rule can run on that simulated reading, so the loss cannot be larger. The verifier checks both bounds independently of the solver. Pivot counts are diagnostic metadata.

## Computation

For d states, n original readings and m replacements, keep one action per original reading. Any unused actions can be discarded from an optimal original policy, which can only reduce the replacement's reward. Let p be a prior, W its row-wise product with the reward matrix and v the replacement's per-reading reward contributions. For channels A and B maximize

    sum(i,j) A[i,j] W[i,j] - sum(b) v[b]

over nonnegative variables with sum p ≤ 1, W[i,j] ≤ p[i] and
v[b] ≥ sum(i) B[i,b] W[i,j] for each b,j. Spare prior mass can be assigned anywhere while holding W fixed. The dual prices on the last constraints give the simulator after filling any unused row mass. This is the finite [randomization criterion](https://arxiv.org/pdf/1402.4884) with total variation equal to half the L1 distance.

The exact simplex starts with slacks and uses [Bland's rule](https://people.ohio.edu/melkonia/math4620/bland.pdf). Dense tableaux are intended for small, trusted models. The sum of variable and constraint counts before slacks is limited to 384. The default 1000-pivot limit raises RuntimeError on exhaustion. Neither guard bounds integer bit length. Run both directions for an absolute difference bound. Repeat use, dependence across workers and uncertainty about channel rows need separate analysis.
