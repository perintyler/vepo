# Named fault audits

Use `audit.plan` for a small, fixed panel where any subset can be checked in one call. Each reply must give one stable Boolean per requested name. True means faulty. The default error budget is zero, so a run checks every path. A partial run returns its unchecked paths explicitly. Never treat them as verification receipts.

```python
from fractions import Fraction
from audit import plan

names = ["engine", "parser", "ui"]
audit = plan(names, r=1, calls=2, error=Fraction(1, 3))
assert audit.worst_error == Fraction(1, 3)
assert audit.mean_submissions == Fraction(8, 3)

def inspect(batch):
    return {name: name == "parser" for name in batch}

# Replay a specific early branch and the identity permutation for illustration.
draws = iter([0, 2, 1])
result = audit.run(inspect, draw=lambda limit: next(draws))
assert result.batches == (("engine", "parser"),)
assert result.faults == {"parser"}
assert result.unchecked == {"ui"}
```

Omit `draw` to use fresh private randomness. The guarantee requires independent uniform integer draws from zero through limit minus one. Replaying fixed draws does not provide it. A path's state must be fixed before these draws. Bind reads to one immutable Delta. If a check fails to run, propagate the error. Do not map a missing observation to a clean result.

## Guarantee and scope

* Up to and including r faults, the reported fault set is exact.
* For **each** larger fault set the probability of an incomplete diagnosis is at most `worst_error`, bounded by the requested error. This is a per-run guarantee. The callback must return an ordinary dictionary with exactly the requested keys and Boolean values.
* `mean_submissions` averages over inputs with exactly r faults and the private draws. It is the minimum possible under the stated constraints. There is no promise to minimize elapsed time or the number of calls. The call cap is hard, clipped to the number of paths.
* Supply 1 to 64 distinct nonempty names, 0 ≤ r < n, positive integer calls, and an integer or Fraction error in [0,1]. The planner rejects searches above 100,000 transitions. It never falls back to a heuristic. The unrestricted mask, stable bit and uniform cost assumptions matter. Group-specific restrictions on legal batches can invalidate the guarantee.

## Design

For fixed coins each omission on an r-fault input forces failure after adding that path. Distinct omissions imply distinct failed (r+1)-sets. Before r positives are seen, a final call must cover all remaining paths to be certain on the required inputs. Thus a saving requires observing exactly r positives before the last call. The planner counts the (r+1)-sets where this can be done. For a first batch of size t and j hits, multiply the count on the suffix by the binomial coefficient C(t,j) and sum over j. Maximize over t. Stop when r positives are seen, scan the suffix on overshoot, and resolve all size ties in favor of the largest batch.

The all-count argument in Foundations F88 bounds the stopping probability on larger sets by its value at r+1. The larger tie choice is important. With three paths, r=1 and two calls, opening with either one or two paths separates two of three pairs. Opening with one fails on every triple in the early branch. Opening with two catches the triple. The planner uniformly permutes names and mixes the early branch with complete coverage using an exact rational probability to meet the requested cap.
