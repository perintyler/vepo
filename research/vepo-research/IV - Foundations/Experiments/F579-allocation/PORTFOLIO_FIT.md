# How many chains should check A4 early?

Use `portfolio_fit` with `chain_learner` for a specific two-batch workload.
A single conflict blocks reuse of the whole group. Each of m chains has
eight positions. For pricing, assume the only B change is at 0 and the only
possible A change is at 4. Every task draws a fresh hidden probability U.
Conditional on U, its chains mark A4 independently with that probability.

Collect N independent tasks with the same t probes of A4 per task, assigned
before seeing outcomes. Entry i of the histogram counts tasks with i hits.
Use the same environment distribution at deployment. Choose the degree,
grid stride and risk setting before examining the histogram.

```python
from math import comb
from portfolio_fit import plan

# A deterministic fixture with exactly the proportions of Binomial(16, 1/4).
hist = tuple(comb(16, i)*3**(16-i) for i in range(17))
fit = plan(32, hist, degree=10, max_work=15000)
assert 0 < fit.early < 32 and fit.regret < 0.1
```

For the first `fit.early` chains use opening (A mask 208, B mask 7).
Use (224, 3) for the rest. Send all first requests together. Stop on an
observed conflict anywhere. Otherwise finish all chains in one more batch.
The mask choices guarantee at most 11m reads even outside the pricing model.
The statistical estimates alone never authorize reuse.

## Interpreting uncertainty

With k early A4 checks, the first batch costs 5m+k. If all miss, five
additional reads per chain suffice and are necessary on this workload.
Each row bounds the expected surplus over the fixed five reads per chain,
in units of reads per chain. Its target is k/m + 5 E[(1−U)^k].
The plan minimizes the upper endpoint, breaking ties toward fewer early
checks. With probability at least 1−2^(-risk_bits) over training, all
reported intervals cover simultaneously and `regret` bounds the chosen
expected surplus minus the best possible over **all** integer k in [0,m].
A wide bound can make the recommendation uninformative. Drift, selective
logging or different dependence between chains can invalidate this guarantee.

For k ≤ t use exact subsampling. Beyond t, truncate the Chebyshev expansion
at the selected degree and charge the discarded binomial mass. Convert to
count scores in the Bernstein basis, adding a simultaneous Hoeffding radius
using their range. Larger degrees can increase that range sharply. For an
omitted grid point use the next larger k for a lower bound on its miss term.
The code uses exact rational arithmetic.

For G grid actions including both endpoints and degree d, the work limit
charges (t+1)(d+1)² + G((t+1)(d+1)+m+1) units before constructing tables.
This proxy excludes input validation and the variable cost of big integers.
No probes are dispatched by the planner.
