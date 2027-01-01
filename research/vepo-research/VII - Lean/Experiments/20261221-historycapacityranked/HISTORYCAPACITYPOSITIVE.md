# Cache comparisons with a minimum byte limit

```lean
import BudgetBounded
open Cache Cache.BudgetOrder
#check BudgetOrder.two
#check BudgetOrder.restricted
#check BudgetOrder.sharp
#check BudgetOrder.spectrum
```

Use HISTORYCAPACITY.md. Suppose tests allow arbitrary slot counts, a byte limit of at least m and per-key weights from 0 through b. A comparison asks whether every tested budget accepted by the first system is accepted by the second.

The full test power for arbitrary systems is recovered exactly when b > m. In fact weights 0 and m+1 alone suffice. Multiply each binary weight by m+1 and replace a byte limit q by (m+1)q+m. Every resident list has exactly its old fit decision.

For sharpness take a single state with a required hit on one Boolean key, and compare it with a state demanding the other key. Neither is a designated cold start. When b ≤ m and a slot is available either key always fits. At one slot and byte limit m, set the first weight to zero and the second to m+1. Only the first system works.

## What weaker tests can detect

For any m and b, transfer under the restricted tests holds exactly when both conditions below hold.

1. Transfer at all slot counts with zero weights and byte limit m.
2. Provided the first system ever works, each finite set W jointly forced at a second-system state with b|W| > m is jointly forced at one first-system state.

The first condition includes invalid error flags and forced starts. Small sets still matter to the slot limit even when every permitted byte limit covers their maximum cost. See HISTORYCAPACITYSHARED.md for the lower threshold when changing observations on the same traces.

```sh
python3.13 -B research/lean/library.py check Cache.BudgetOrder.restricted
python3.13 -B research/lean/historycapacitypositive_controls.py
```

These are universal implication tests. A particular system pair may need fewer tests. The examples use synthetic capacities. No production cache behavior is inferred.
