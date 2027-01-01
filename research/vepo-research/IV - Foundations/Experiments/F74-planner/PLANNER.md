# Find a witnessed interaction on a small measurement menu

Use `planner.plan` when only some combinations of edits can be evaluated. Supply exact stable integer or Fraction costs keyed by edit bit masks. Include zero, all singleton masks and the grand mask of n consecutive bits starting at bit zero (n ≥ 2). The unread collection lists up to eight further available masks. Each new reading costs one. All disjoint splits between available nonempty teams and an available union qualify.

Run from research/foundations with Python 3.13.

```python
from planner import plan

known = {0: 0, 1: 0, 2: 0, 4: 0, 8: 0, 16: 0, 32: 0, 63: 1}
unread = {7, 56, 3, 24}
measurements = {7: 0, 56: 1, 3: 0, 24: 0}
waves, budget = 2, 3
while True:
    step = plan(known, unread, waves=waves, budget=budget)
    if step.worst is None:
        raise RuntimeError("no guaranteed strategy within these limits")
    if step.witness:
        print(step.witness)
        break
    print(step.batch)
    known.update((m, measurements[m]) for m in step.batch)
    unread.difference_update(step.batch)
    waves -= 1
    budget -= len(step.batch)
assert step.witness.effect.lo == 1
```

The first batch reads the first triple. Here its zero cost leads to a second batch measuring the other triple and its pair. A nonzero first reply would require just the first triple’s pair. The receipt records two disjoint masks and an exact interval for the union cost minus both team costs plus the baseline. Use an evaluator whose observations remain valid together. The module plans requests and does no measurements or Vepo mutations.

The optional budget caps additional readings. `worst` is the least worst-case count among deterministic strategies within the limits. Zero means a measured witness is available. None means some consistent replies can defeat every proposed strategy under those limits, even though particular replies might expose a witness.

For each state, consider replies that can defeat every strategy from there. All currently measurable split equations must hold. For every possible next batch there must exist replies that still defeat search. Eliminate those coordinates from the child's affine equations by exact Gaussian elimination and pool the resulting constraints for all batches. This works because the unread costs are unrestricted rationals. After substituting current readings, a nonzero constant in a batch projection proves that every reply permits success. Choose such a batch at the smallest feasible budget and repeat. The number of batches considered across states grows exponentially in the unread count, and rational arithmetic can grow expensive. For long ordered prefix menus or interval enclosures see [RECEIPTS.md](RECEIPTS.md).
