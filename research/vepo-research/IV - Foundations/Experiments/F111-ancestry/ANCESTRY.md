# Sharing work across candidate revisions

Use this research planner when every candidate needs the same number of stages, a failed stage spoils all descendants, and each new stage independently survives with probability p. Decide the entire ancestry before any observations. A shared prefix costs once. Each leaf pays a terminal fee. The objective is the chance that at least one path survives.

```python
from fractions import Fraction
from math import log
from ancestry import plan, component

p = Fraction(1, 2)
jobs = plan(2, 5, p)
assert jobs.parents == (0, 1, 0, 3, 3)
assert jobs.leaves == (2, 4, 5)
assert jobs.failure == Fraction(15, 32)
# The continuous comparison is per unit of cumulative hazard.
step = -log(p)
limit = component(2 * step)
assert -log(jobs.failure) / (step * jobs.cost) <= limit.rate + 1e-12
```

The example splits five ticks across a pair of candidates sharing their first step and a third with its own first step. Spending four ticks on two independent paths would give failure 9/16. The extra tick is insufficient for a third independent path.

## Exact discrete plan

Vertex zero is your saved base. Vertex i follows `parents[i-1]`. Index order is topological. Independent siblings can run in parallel. Each nonroot vertex costs one tick and each terminal vertex costs an additional `fee` ticks. Supply integer depth, fee and total budget sufficient for one path, with nonnegative fee and budget at most 256. Supply p strictly between zero and one as a Fraction with denominator below 2^64.

For each remaining height and budget i the planner tries every feasible first component allocation j. It multiplies failure of the new first step and its continuation (1−p+p times continuation failure) by failure of the remaining forest on i−j ticks. At zero remaining height pay the terminal fee. This recurrence includes arbitrary branching and unused ticks. It takes O(depth × budget²) rational operations, with O(depth × budget) stored splits. The small budget limit bounds table size. Arithmetic cost depends on probability precision.

## Checking saved leaves

Call `run(root, paths, extend, depth=..., budget=..., survival=p, fee=0)`. Supply a full saved Delta ID and unique literal relative paths to ordinary nonexecutable Python files. For each index, the trusted in-process callback `extend(parent, index)` must provide `Extension(index, parent, saved)` for a distinct saved child built on that parent. The callback owns revision creation, expected-ID guards and any required Slot isolation. It can also replay an existing manifest. The planner does not edit the repository. Missing or repeated child IDs, including reuse of the root, abort before inspection.

All extensions are bound before any leaf is checked. By default every terminal ID receives one Vepo syntax call over the complete panel. A custom trusted `inspect(saved, panel)` must return a dictionary mapping every name to a Boolean, true on fault. The returned trial records each extension and each leaf ID with its faulty names. An empty fault tuple only means a clean panel for that checker. There is no automatic acceptance, retry or merge.

Parent receipts are caller attestations. Distinct IDs alone establish neither graph ancestry nor statistically independent outcomes. Two IDs may contain identical code. The exact model probability belongs to the plan. A trial reports observations separately. Syntax errors may be repaired downstream, violating the inherited-failure model.

## Continuous rate comparison

If arc length t costs t and survives with probability exp(−t), `component(height, price=0)` estimates the best negative log failure per total cost for a freely repeatable component. Each leaf costs an additional price. Use height = depth × step and price = fee × step. The mathematical optimum upper bounds the discrete rate per hazard unit, even with arbitrary branching. Floating point output is a numerical comparison and can round either way.

The finite reduction in Foundations F110 shows that a single chain or a synchronous binary tree suffices under these prices. Start with the returned stem once. At each successive length double the width, then extend every branch by that length. The result stays compact. For J fork levels the terminal length is log b, and earlier gaps from the bottom up are log(4−4/(2^i b)) for i from 1 through J−1. The stem takes the remainder. The search uses the only possible increasing zero of the surplus for each J. A zero stem decomposes into independent starts, and zero terminal lengths can be contracted. The numerical domain is height in [0.01, 12] and price in [0, 10000]. Nearly tied schedules can differ in width. The continuous optimizer has no fixed total budget and cannot directly replace a discrete plan.
