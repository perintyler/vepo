# Can the corpus be repaired within budget?

```lean
import BranchRepairLaw
open Envelope Envelope.HistoryBranchRepair
#eval preview (some true) HistoryBranchBoundary.simple 2
#eval preview (some false) HistoryBranchBoundary.simple 3
#eval preview none HistoryBranchBoundary.simple 0
#check HistoryBranchRepair.law
#check HistoryBranchRepair.success
#check HistoryBranchRepair.shortfall
#check HistoryBranchRepair.extendsPlan
```

The budget counts successful non-hit acquisitions at unit cost. The hit set stays fixed. Mode none means reduced, some false means joint, and some true means raw. The test asks whether the corpus can support every menu of the chosen interface in the sense of HISTORYBRANCHHIERARCHY.md.

Use solve for the actual patterns and preview for packed masks. With budget b, solve plans up to b + 1 distinct patterns, without applying any operation in Vepo.

| Result | Interpretation |
| --- | --- |
| true, list | A minimum-length sufficient extension. Its length is at most b. |
| false, list | A certificate of infeasibility. These b + 1 distinct acquisitions are required in every successful extension. |

Each diagnostic removes exactly one outstanding obligation when appended as a successful non-hit. Earlier choices remain a prefix as the budget grows. The implementation only evaluates the compact checker and the neighbors of current acquisitions at each step. The proof compares this with a specification that enumerates the cube.

The raw example returns (false, [2, 4, 6]) and the joint example returns (true, [2, 4, 6]). Here the required sets coincide and the budgets differ. The reduced example returns (true, []). The negative output can exceed budget by one because it is evidence for a lower bound. It need not include all missing acquisitions. Recompute if hit status changes. This does not certify that a cache controller can realize the planned events.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchRepair.law
python3.13 -B research/lean/historybranchbudgetrepair_controls.py
```
