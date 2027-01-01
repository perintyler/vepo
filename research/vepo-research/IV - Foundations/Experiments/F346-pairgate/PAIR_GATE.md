# Plan a gate requiring two successes

Use this offline planner for 2 to 4096 binary checks. Each historical outcome must be complete. Supply 1 to 65536 pairs of an active bit mask and a positive count below 2^63. Repeated masks are allowed. The objective is minimum probability of still needing an answer after all but one check. A count is for the **exact** active set. A row with three successes contributes to total weight only.

```python
from fractions import Fraction
from pair_gate import optimize
from quota import resolve

width = 4
plan = optimize(width, ((5, 1), (9, 1), (10, 1), (4, 3)))
assert plan.risk == 0
assert plan.fixed_risk == Fraction(1, 6)

# Simulate a new outcome. Read a bit only when the plan requests it.
row = 0b0011
active = 0
unseen = (1 << width) - 1
skip = plan.order[-1]
found = False
for index in plan.order:
    if index == skip:
        continue
    bit = 1 << index
    unseen ^= bit
    if row & bit:
        active |= bit
        if not found:
            skip = plan.parent[index]
            found = True
assert unseen == 1 << skip
answer = resolve(width, 2, unseen, active)
if answer is None:
    answer = resolve(width, 2, 0, active | (row & unseen))
assert answer is True
```

The final index in the order is the root. Before seeing any success, leave it for last. On the first success, reserve its parent instead, even if this means inspecting the root later. Do not change the reservation after a second success. Stop as soon as the result is logically certain. When one outcome remains and the answer is unresolved, obtain it before deciding.

Both risks refer to the supplied counts. The fixed alternative always omits `fixed_index`. Zero empirical risk gives no guarantee on future rows. Validate on independent workloads before estimating operational benefit.

## Why the planner works

In any adaptive policy, follow the order used on an all-zero row and put the omitted index last. For each earlier index i, consider a singleton success at i. The eventual omission is later in the order. Treat that omission as the parent of i. These links form a rooted tree. Exactly the nonroot singletons and the pairs linked by an edge remain unresolved. Conversely any tree works by putting children before parents and using the reservation rule above.

Choose a root maximizing singleton mass. Independently choose a minimum spanning tree weighted by pair counts. A fixed omission restricts the tree to a star centered at the omitted index. The planner reports the best such star as a comparison.

An unrecorded pair has weight zero in this objective. Traverse the complement of the recorded positive edges to find the zero components, then join them with Kruskal's algorithm. After reading the rows, storage is linear in the number of inputs plus distinct recorded pairs. The algorithm never materializes the complete set of pairs unless all are in the data.
