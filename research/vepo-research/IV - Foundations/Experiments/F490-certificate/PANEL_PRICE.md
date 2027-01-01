# Pricing a forecast rule under shared task difficulty

Place `research/foundations` on PYTHONPATH. This offline calculation can evaluate a rule chosen under one nominal accuracy against calibration panels with varying accuracy. It dispatches no work.

```python
from fractions import Fraction as F
from forecast_plan import forecast
from panel_price import cost_curve, certify

rule = forecast(F(1, 2), F(3, 4), 64, 16, batches=2, width=3)
curve = cost_curve(rule, F(1, 2), 64, 16)
# Index by how many forecasts were correct among four on the same task.
steady = [1000 * n for n in (1, 12, 54, 108, 81)]
mixed = [1000 * n for n in (1, 4, 6, 4, 17)]
assert certify(curve, steady, labeled=True).compare(8) == "buy"
assert certify(curve, mixed, labeled=True).compare(8) == "decline"
```

These synthetic histograms have equal mean accuracy 3/4. The first uses independent replies of fixed quality. The second mixes equal numbers in expectation of perfect tasks and tasks with random guesses. A nominal rule costing 107/16 under the first law costs 19/2 under the second. Staying costs 8.

## What is covered

Use independent, identically distributed calibration tasks with a common fixed panel size. Conditional on task accuracy q in [1/2, 1] and binary truth, each reply is independently correct with probability q. For the decision population, q has the calibration distribution and is independent of the truth. Prior, mistake losses and charges must be supplied for that population. Incorrect inputs, selection on answers, reused tasks, adversarial replies and distribution shift can invalidate coverage.

Use counts of correct replies if outcomes are known. With `labeled=False` use counts of affirmative replies. Score tables are then symmetrized so either truth gives the same conditional score. A panel means a fixed set of observations, including any replies the rule would have skipped. Do not use counts from selectively stopped logs.

The returned interval covers expected total cost at confidence at least 95% under the model. Comparing with a fixed price returns buy or decline only for strict separation. Overlap means uncertain. Contradictory bounds raise an error. A narrow interval certifies the rule's cost under the assumptions. It says nothing about the optimality of its choice of widths.

## Method

`cost_curve` pads all paths to the longest with ignored replies and indexes cost by total correct. Conditional on this total, correct positions are uniformly random. At each branch average the continuation costs with hypergeometric weights. Charge only requested replies and nonempty batches.

The cost and the mean of any score table are polynomials in q written in the Bernstein basis. If the panel is at least as wide as the longest path, the padded cost table is an automatic score. Supply additional tables using `scores` with one entry per histogram bin. For shorter panels only explicit scores can improve on the unconditional range. Scores can be signed. Use integers or fractions. Both widths are limited to 64.

For each table, pad both polynomials to a common degree, subtract the score from cost and restrict to [1/2, 1] by repeated midpoint averaging. The remaining coefficients enclose the residual by convexity. Add the observed score mean and a sampling allowance equal to the sum of adjacent absolute score differences times ceil(√(2N))/N for N tasks. Summation by parts makes this valid on one simultaneous empirical distribution band. Intersect all bounds. The same band supports comparing multiple scores or rules on this histogram, including after inspecting it.
