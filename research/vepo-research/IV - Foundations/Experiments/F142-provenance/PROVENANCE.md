# Private inspection of trials with shared inputs

Use `provenance.py` to look for an actual fault among saved targets when there is evidence about both their random inputs and their marginal fault rates. The bound is on the probability of observing no fault under that model. It is not a posterior probability that uninspected targets are clean.

A trial binds one full saved ID and one literal Python path to a tuple of distinct source names. Each source is an independent random variable, possibly vector valued. Every fault flag is a fixed function of its listed sources. List shared randomness under the same name wherever it can influence the result. Add a distinct private source for any trial-specific randomness. A shared identifier for a deterministic file alone does not imply any such law.

Choose the panel, source map and common lower bound p on fault probability before seeing the flags. The promises must still hold conditional on information used to plan. The verifier does not infer independence or p from the paths, revisions or their contents. If the promises are unjustified, use the planner only as a scheduling heuristic. Do not replace a mandatory check with this experiment.

## Example

Run in `research/foundations` with Python 3.13. These IDs are for a planning example only.

```python
from fractions import Fraction
from provenance import Trial, plan

jobs = tuple(Trial(str(i) * 64, "a.py", tuple(names))
             for i, names in enumerate(("ab", "bc", "ca")))
choice = plan(jobs, 2, Fraction(1, 2))
assert choice.randomized and choice.miss == Fraction(5, 12)
```

For real IDs use `run(jobs, budget, p)`. It rechecks the panel and computes the plan. It draws the entire list privately before any inspection and checks each selected target at most once. It stops at the first named fault. The result records the design, selected zero-based indices and observed trial and fault pairs. A missing witness means the inspections found nothing. The default adapter calls Vepo syntax on the exact ID and path. An incomplete or malformed named response raises an exception. A custom adapter must be trusted to return stable Boolean fault labels for the requested target.

The bound on a randomized plan averages over both the source draws and independent uniform ticket draws with replacement. A controlled draw callback is useful for transport tests. A public or replayed list need not have that guarantee. If two of the three example trials are announced in advance, an adversary can make both fault flags equal to the same shared fair bit, allowing a miss with probability 1/2. A private list improves the bound even though repeated targets are possible.

## Checking the bound

Use `certify(jobs, budget, p, tickets, randomized=True)` for an independently supplied nonnegative integer allocation. Let T be total tickets and d the largest incident ticket total over sources. Dividing by d gives a fractional matching. Write J for the number of tickets on flagged targets.

* Fixed schedules inspect every positive-ticket target until a fault or exhaustion. The fractional form of Hölder bounds a miss by (1−p)^(T/d).
* With B private draws the conditional miss probability is ((T−J)/T)^B. For any 0<r≤1 upper bound this by C r^J, where C is the maximum of ((T−j)/T)^B r^(−j) on the integer grid. The fractional moment bound gives E r^J ≤ (1−p+p r^d)^(T/d). The code searches a rational grid for r, then uses integer comparisons to round the resulting bound up to a multiple of 2^−48.
* One draw alone gives miss at most 1−p. At B=2 the variance bound for a fractional matching gives a further bound (1−p)²+p(1−p)d/T. For this argument one may independently thin each fault to marginal p, only increasing the chance of a miss.

See [Wang et al. on fractional matching concentration](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf). Do not generalize the two-draw formula by taking higher moments of an independent binomial count. That comparison can fail even when T/d is an integer.

The search gives a ticket to the trial with least total source price, multiplying each touched price by 5/4. It compares the largest T/d reached along 128 steps with the best such prefix whose support fits the read budget, choosing by verified bound. Neither search is guaranteed globally optimal. Up to 64 trials, 256 source incidences and 128 tickets are supported. Use exact Fraction forecasts strictly between zero and one with denominator below 2^48 and a positive integer budget no larger than the panel.
