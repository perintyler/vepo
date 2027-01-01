# Checking a finite team in two batches

Each chain has eight positions. On any chain, an A mark at or above
a B mark blocks reuse for the entire team. The inspector accepts arbitrary
immutable bits and any tuple of distinct early chain IDs. The planner
estimates how many chains to check for A4 early under a narrower workload.

```python
from random import Random
from team_inspection import inspect, plan

# Exactly one mark among eight chains, sampled in panels of four.
fit = plan(8, (50000, 50000, 0, 0, 0), degree=4, max_work=2000)
# Fixed seed for replay. Draw a fresh independent subset in deployment.
early = tuple(Random(31).sample(range(fit.chains), fit.early))
def probe(batch):
    return tuple((s == "B" and i == 0) or (h == 6 and s == "A" and i == 4)
                 for h, s, i in batch)

result = inspect(8, early, probe, budget=88)
assert result.witness == (6, 4, 0)
```

Bind each zero-based (chain, side, position) to an immutable snapshot.
Return a tuple of booleans in request order. A positive receipt identifies
an observed (chain, A position, B position). A negative receipt provides
a cut per chain, with B observed clear below it and A observed clear from
it onward. The hard cap is 11 times the number of chains.

## When to trust the cost estimate

The model uses B0 marked on every chain, with no other B marks. Only A4
can mark on A. Its flags across chains can have **any joint distribution**.
Training tasks must be independent draws from that same distribution.
Within each task sample t distinct chains uniformly, independently of the
flags. Give the planner a tuple whose entry i counts tasks with i hits.
At deployment choose a uniform subset of the recommended size before
seeing that task. Named selections can change the expected cost.

A grid row for k early chains bounds k/m plus five times the probability
that all k miss. Add five for the full expected reads per chain. Fix the
settings in advance. With probability at least 1−2^(-risk_bits) over
training, all row intervals cover and the regret bound applies to expected
reads per chain compared with the best uniform size, including those off
the grid. No statistical claim is required for the inspection result.

For k ≤ t the score is the fraction of empty k-subsets in the observed
panel. For k > t, view the panel as sampled from a uniform k-subset.
Approximate the indicator that its hit count is zero with a Chebyshev
polynomial. Binomial moments under sampling without replacement convert
that polynomial to scores on the observed count. Choose among degrees
zero through the specified maximum using the smallest sum of worst bias
and a Hoeffding radius. This uses sample size and score range alone.
See PORTFOLIO_FIT.md for the confidence calculation.

For G grid points including zero and m, panel size t and degree cap d,
`max_work` limits G(t+1)(d+1)² score units. This proxy excludes reading
the histogram and variable costs of exact integer and rational arithmetic.
