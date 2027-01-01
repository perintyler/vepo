# The price of anonymous dispatch

A coordinated plan names h distinct investigations. Anonymous agents each try one. Within a wave they independently draw from the same distribution. They may see past attempt identities between waves. Repeats add no value. Feedback has no price in this model and no quality observations are available. If you can give every worker a distinct slot, you can assign the plan directly.

```python
from anonymous import plan, target_loads
from random import Random
from fractions import Fraction

p = plan(tasks=3, rank=3, agents=3, waves=2)
assert p.ratio == Fraction(2, 3)
print(p.simulate(Random(26)))
loads, agents_per_task = target_loads(1000, 2, .9)
print(loads, agents_per_task)
```

The guarantee is relative to a supplied static plan. In each exogenous world, suppose the reward of a subset of the plan is the maximum over alternatives of a sum of nonnegative bundle values. A bundle pays if all its at most r investigations were attempted. For example r=1 allows keeping the best feasible subset of successful proposals with additive scores, even when feasibility is complicated. A minimum of three specific results together needs r=3 in this model.

The ratio is the exact worst-case expected reward fraction at rank r. Symmetry gives every r-subset the same inclusion probability. Smaller bundles get at least that fraction. Apply this to the winning alternative on the full plan. Equal weight on every r-subset attains the bound.

For a small plan use plan for the exact fraction. Each entry decisions[u, m, w] gives the next wave length with u tasks unattempted, m agents left and w waves left. Draw independently with replacement from the unattempted tasks. plan may trim excess waves. The simulation returns index tuples and runs no actual agents. The dynamic program tracks exact rational probabilities, so large budgets can exhaust memory or recursion depth. An optional charge function may raise to stop a search.

For large r and fixed wave count, target_loads gives an asymptotic estimate. Multiply the total cost by h. Each wave's load is per task still pending at its start. Round down and cap at remaining budget, spending the remainder in the final wave when needed. Large-r estimates can be inaccurate for small ranks. They assume free synchronization, reliable attempt tracking, identical costs and independent draws. Repeated independent tries with varying success, interaction costs, or a discount for individual specialization require another model.
