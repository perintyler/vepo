# Buying forecasts before choosing a revision layout

Use `research/foundations` on PYTHONPATH. A yes predicts that a designated set of files will receive a later correction. Choose between keeping their placement near the original edit and moving it near the predicted correction. Supply the extra read costs of the two possible mistakes relative to knowing which scenario occurs. Prices and losses must use the same units.

```python
from fractions import Fraction as F
from forecast_plan import forecast, leading_losses

plan = forecast(F(1, 2), F(3, 4), 64, 16, batches=2, width=3)
assert (plan.width, plan.cost) == (1, F(107, 16))
assert plan.after(0).action == "stay"
more = plan.after(1)
assert more.width == 3
assert more.after(2).action == "move"

losses = leading_losses(13, 48, 35, 2)
assert losses == (10752, 2688)
priced = forecast(F(1, 2), F(3, 4), *losses, batches=2, width=3, worker=168)
assert priced.cost == 168 * plan.cost
```

An `ask` action requests exactly `width` replies. Use `after(yes)` once with the total number of affirmative replies. Each successor reports expected remaining cost before its action. The objective includes the optional `setup` charge once per nonempty batch and `worker` per reply. Stops win ties, then smaller widths. At equal terminal risk stay wins. This offline planner dispatches nothing and does not change the repository.

## Scope of the losses

The optional helper uses a leading approximation for histories of three-file additions, one possible later revisit of one to three files from a single edit, exact group counts and two verification batches. The three positive lengths measure the prefix, delay to the revisit and suffix, in full events. Boundary conventions differing by one event can affect finite costs. Use actual losses directly when available.

Write n for the sum of the lengths, a for prefix, d for delay and c for suffix. Set g to 2, 4 or 5 for one, two or three files. For a partial revisit the placement penalty is n min(d,n−d)/3, otherwise zero. Moving costs g a d plus the penalty on a revisit and another g c d if it never occurs. Staying costs g c d on a revisit and zero otherwise. These are the terms above a common baseline. If moving is dominated the helper returns zero missed-move loss. The planner optimizes the supplied losses exactly. The approximation alone cannot establish an exact finite choice.

## Assumptions and cost

Votes are conditionally independent given the binary outcome with common symmetric accuracy strictly between one half and one. Use integers and fractions. Prior and quality are inputs requiring external calibration. Correlated forecasts, missing replies, changing prices and asynchronous arrival can change the result.

The net vote margin z suffices because each yes multiplies the odds by the accuracy odds and a no divides by them. Work backwards by batch. From the next decision values apply the single-reply predictive expectation k times before adding the charge for k votes. No further decision is made inside those k replies. Minimize over every allowed width and stopping. With b batches of width at most w, this uses O(1+(bw)²) rational operations and at most that many stored references. Integer bit lengths also affect cost. The offline implementation limits bw to 512.
