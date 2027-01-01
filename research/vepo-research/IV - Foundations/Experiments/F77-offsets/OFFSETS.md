# Choose measurements that distinguish new effects

Use this research module when each job returns a known linear combination of unknown effects plus a fixed unknown offset shared within its environment. For example, an exact operation counter may include a fixed setup cost on each runner. The coefficients, cache validity and offset model must come from the caller. Timing jitter, changing setup costs, unknown interactions or stale cache entries can invalidate the conclusions.

Run with Python 3.13 from research/foundations.

```python
from offsets import Job, choose

jobs = [
    Job("base", "A", (0, 0)),
    Job("parse", "A", (1, 0)),
    Job("other", "B", (1, 0)),
    Job("both", "B", (1, 1)),
]
design = choose(jobs, 3, cached=["base"])
assert design.jobs == ("parse", "other", "both")
assert len(design.contrasts) == design.upper == 2
readings = {"base": 7, "parse": 12, "other": 25, "both": 28}
for c in design.contrasts:
    print(c.job, c.reference, c.row, c.value(readings))
```

The first comparison identifies a cost of five. The second identifies three despite a different setup cost. Each contrast subtracts two readings in the same environment. Its row gives the exact linear combination measured. Inputs use integers or Fraction values. All job names must be unique, including jobs whose measurements are already cached. All jobs cost one new reading unless cached.

The result lists only new jobs. Its contrast rows are independent even after accounting for all target combinations known from cache. The number of those earlier dimensions is `cached_rank`. The maximum achievable additional dimension lies between the number of returned contrasts and `upper`. Equality certifies optimality for this objective. High rank alone does not guarantee that a particular desired direction is identifiable.

The selector uses a cached reference whenever possible. In each other environment, taking one reference makes all its differences available at one additional job each. Rank increases from opening environments have diminishing returns. Greedily order them by that increase, breaking ties by first appearance, then choose the best prefix after paying for references. At each prefix, the sum of the largest s remaining increases bounds how much any s environments can add to it. Combining those bounds with the budget gives the reported upper bound. The selector may fall short of the optimum. Its uniform guarantee is at least three quarters of the optimal additional dimension in this model.

The code uses exact rational elimination. It neither dispatches jobs nor checks whether the model fits a given repository.
