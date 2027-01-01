# How many workers can a round use productively?

Suppose each independent investigation has one true candidate. One worker can
test one candidate per round. All workers in a round start together. Results
arrive before the next round. A hit identifies the answer. After all but one
candidate have been ruled out the last one can be inferred.

```python
from fractions import Fraction
from worker_capacity import worker_capacity

plan = worker_capacity((3, 1, 6), 2)
assert plan.order == (2, 0, 1)
assert plan.peak == Fraction(10, 13)
assert set(plan.mixture) == {
    (Fraction(10, 13), (1, 1)),
    (Fraction(3, 13), (0, 2)),
}
```

Put `research/foundations` on the Python import path. Input weights are positive
integers in the original candidate order. There must be at least two candidates.
Use the returned zero-based order to test candidates from most to least likely.
Draw a schedule per investigation from the mixture, or assign schedules in
those proportions to independent copies. Each tuple gives the number of new
probes to issue in each round if no earlier hit occurred.

For 13 copies in this example, start ten of them with one probe each. Pause
the remaining three. In round two, the ten started investigations need four
more probes on average. The other three take two probes each. Both rounds thus
average ten workers. Actual demand in the second round can exceed ten.

## What the certificate proves

`peak` is the minimum possible maximum **expected** round demand per investigation
among mixtures of plans that identify the answer with certainty. It measures a
capacity threshold for large independent portfolios. A finite team needs slack
to handle fluctuations. The model assumes independent noiseless tests with no
dependencies between investigations. It performs no probes or deployments.

Each schedule has a load vector. A batch of b probes after i earlier misses has
expected load b times the prior probability outside the first i candidates.
For fixed batch sizes, putting more likely candidates first can only decrease
later loads. The mixture attains the reported peak. Conversely, `prices` are
nonnegative round weights summing to one. Every possible schedule has weighted
load at least the reported peak. This lower bound survives mixing.

The solver uses exact rational simplex with column generation. A dynamic
program finds the least expensive schedule for given prices using the round
and number of earlier misses as state. This avoids listing all schedules.
For R rounds and m candidates the pricing step takes O(R m²) arithmetic
operations. The simplex maintains an R by R inverse with lexicographic pivoting.
The pivot count has no polynomial guarantee. `pivot_limit` defaults to 1000
and exhaustion raises `RuntimeError`. Use this offline tool for modest problems.
