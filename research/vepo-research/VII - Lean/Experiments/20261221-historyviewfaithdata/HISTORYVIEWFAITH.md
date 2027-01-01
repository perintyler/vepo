# Does the repaired corpus validate this key map?

```lean
import ViewFaithCases
open Envelope Envelope.HistoryFaithRepair
#check HistoryFaithRepair.verifyLaw
#check HistoryFaithRepair.conflict
#check HistoryFaithRepair.globalLaw
#check HistoryFaithRepair.rawLaw
#check HistoryFaithRepair.jointLaw
#check HistoryFaithRepair.reducedLaw
#eval compareMenu []
#eval compareMenu oneWord
```

HISTORYVIEWJOINT.md asks whether a corpus can be repaired to make its acquisition checks sufficient for all supported menus, with a policy that serves the prescribed hits. A particular key map may still fail those checks. Use verify when the key must distinguish each hit from every distinct acquired pattern after repair.

Scan pairs of hits and acquisitions, including the new patterns from the recognition solver. When the ordinary decision passes, testing this minimum repair is necessary and sufficient. Every passing list must include those patterns. If clash returns a pair, no larger recognition budget can remove that collision for the same corpus, interface and key. An incomplete list may omit a collision when the recognition budget is too small.

For a menu of legal comparison words, suppose that equal keys agree exactly with equal replies on the pairs checked. After the solver succeeds, the local test is equivalent to identifying each hit among **all** patterns, including unacquired alternatives. Other pairs may collide. The three specialized theorems give the actual encodings.

| Mode | Encoded menu key |
| --- | --- |
| Reduced | Disjointness profile of the leaf groups |
| Joint | Pairs of raw bits and disjointness bits |
| Raw | Raw comparison bits |

The one-bit example returns ordinary success, faithful failure and the packed collision (0,1) for an empty menu. The single legal word separates the masks at the same budgets. The second result is true, true, none.

The graph controls compare the Lean decisions with independent winner calculations. Disposable Vepo IDs fix the order for the projected run. Shortcut masks, extension edges, cache events and comparison menus are modeled. This does not certify a production decoder or native cache policy.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFaithRepair.alias
python3.13 -B research/lean/historyviewfaith_controls.py
```
