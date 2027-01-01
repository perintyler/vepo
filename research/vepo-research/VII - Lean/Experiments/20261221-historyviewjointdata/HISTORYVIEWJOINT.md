# Joint decision for a proposed batch and a recognition budget

```lean
import ViewRepairCases
open Envelope Envelope.HistoryViewRepair Envelope.HistoryHitRepair
#check HistoryViewRepair.factor
#check HistoryViewRepair.success
#check HistoryViewRepair.robust
#check HistoryViewRepair.budgetFailure
#check HistoryViewRepair.policyFailure
#eval checkList [hotT] 0
#eval checkList [hotT,fill] 0
#eval checkList [badHit] 0
#eval checkList [badHit,fill] 0
```

Fix one old witness trace and retain the original reset index. The proposed batch may contain arbitrary events. A repair adds successful non-hit singleton traces on the two-site history family. Each costs one unit. See HISTORYVIEWCORE.md and HISTORYBRANCHBUDGETREPAIR.md.

Use report for two independent results. Its first component gives the recognition verdict and either a minimum repair or b + 1 distinct mandatory patterns demonstrating a shortage at budget b. The second gives a cache failure sublist or none. Containing that sublist prevents any solution at the same cache capacity for every recognition mode and repair budget. Removing it does not guarantee success.

The reason for the separation is that repairs add no hits. At any fixed depth the very same resident assignments work before and after those repairs. On joint success use the old depth from ViewFirst.chooseDepth and ViewShared.joint compiled for the old and proposed batches. The latter also works after repair for any supplied schedule satisfying Chosen and Pace. Each selected depth at a repaired cut must work globally on the unaugmented union, and a step may reduce preview by at most one.

The examples report recognition, packed repair masks and optional cache witness size. An added hit requires mask one, and supplying it resolves recognition. A hit on the first event also has this recognition problem, but supplying mask one still leaves an impossible cold hit.

No key separation is assumed by this decision. Use HISTORYVIEWFAITH.md to check a specific key map.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryViewRepair.toggle
python3.13 -B research/lean/historyviewjoint_controls.py
```
