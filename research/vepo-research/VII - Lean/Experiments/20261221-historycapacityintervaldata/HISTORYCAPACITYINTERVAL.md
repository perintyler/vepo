# Comparing cache budgets with independent size intervals

```lean
import BudgetRangeLaw
open Cache Cache.BudgetRange
#check BudgetRange.endpoints
#check BudgetRange.law
#check BudgetRange.uniform
```

For each key, allow any natural weight between its own lower and upper bounds. Vary slots freely and impose a byte limit of at least m. Use the observation graph and forced holdings in HISTORYOBLIGATIONS.md. The comparison asks whether every allowed capacity that works for the first graph works for the second.

If the first graph works at any allowed capacity, transfer amounts to two requirements.

1. Test slot transfer with zero weights at every entry limit, including validity and cold starts. This is a mathematical condition even if zero is outside a cost interval.
2. For each finite set W forced together at one second-graph label, add the upper costs of its keys. When the sum exceeds m, find a finite set V forced together at one first-graph label. The upper cost of W minus V (set difference) must be at most the lower cost of V minus W.

Keys common to both sets cancel. With a common interval [a,b] the comparison is b times the number of keys only in W against a times the number only in V. A large enough minimum cost on extra source keys can compensate for missing keys. For zero lower bounds and uniform upper bound see HISTORYCAPACITYPOSITIVE.md.

The equivalent probe test uses all allowed capacities at lower costs, plus mixed assignments. For a jointly forced W raise its members to upper cost, leave every other key at lower cost, and allow one byte less than its upper sum if admitted. Use truncated subtraction. This assignment maximizes the difference against every source set simultaneously. Testing only the two homogeneous endpoints misses the change from a required singleton A to a required singleton B with both costs in [1,2].

If no source capacity qualifies, implication is vacuous. This includes inconsistent intervals. The unrestricted graph theorem may require infinitely many tests. See HISTORYCAPACITYFINITE.md for finite inputs.

```sh
python3.13 -B research/lean/library.py check Cache.BudgetRange.endpoints
python3.13 -B research/lean/historycapacityinterval_controls.py
```
