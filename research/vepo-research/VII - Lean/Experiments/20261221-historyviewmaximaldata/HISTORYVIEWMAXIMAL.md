# Decide validation against identity without an identifying fallback

```lean
import ViewMaximalDecision
open Envelope Envelope.HistoryMaximal
#check HistoryMaximal.existsTop
#check HistoryMaximal.existence
#check HistoryMaximal.law
#check HistoryMaximal.maximal
#check HistoryMaximal.decision
```

A most informative legal strategy distinguishes every pair distinguishable by any legal strategy. One exists on the finite pattern cube. A legal list has this property exactly when every pair that agrees on it agrees on every legal question. A complete pool from HISTORYVIEWBASIS.md has this property.

Use `decideAgainst` with decidable replies and a complete pool. Set the first flag to false for reader to identity, true for identity to reader. The second flag requires strategies to identify each permitted input when true. The procedure handles two cases.

* If the pool distinguishes all inputs, test eligible keys preserving a single class, as in HISTORYVIEWSTATIC.md.
* If two distinct inputs agree on the whole pool, test just that most informative strategy. In this branch the weaker most informative property alone suffices. If the required identification fails, the answer is vacuously true because there are no allowed strategies.

In the second branch an allowed most informative strategy has a global collision. Distinguishing the sample with any coarser strategy forces the most informative one to distinguish the sample as well. In the reverse test, a destination constant on permitted inputs remains constant under further merging. The argument concerns validation against identity. Two arbitrary readers need a separate theorem.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryMaximal.decision
python3.13 -B research/lean/historyviewmaximal_controls.py
```
