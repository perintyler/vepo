# How many questions recognize one target?

```lean
import BranchAdaptiveLaw
open Envelope Envelope.HistoryBranchAdaptive Envelope.HistoryBranchPool
#eval (menu (fun i : Fin 4 => i.val % 2 == 0)).map fun g => HistoryGroupPanel.pack g
#check HistoryBranchAdaptive.traceMenu
#check HistoryBranchAdaptive.cost
#check HistoryBranchAdaptive.trial
#check HistoryBranchAdaptive.law
```

Fix a target pattern of missing shortcuts on n leaves. Decide whether the input pattern equals this target. Each question gives the reduced winner or its absence as in HISTORYBRANCHCLASS.md. A deterministic terminating tree may choose each supported word after seeing the previous answers. It must answer correctly on every input.

For a target with k missing shortcuts, the minimum number of queries on that target is **k plus one if k < n**. The same budget is optimal in the worst case over inputs to this test. Width zero needs no questions. The example groups are singletons for coordinates 0 and 2 and one group for 1 and 3.

Follow the accepting path and extract each word's group. Every input that matches these bits follows the same path. Hence the groups must distinguish the target from all alternatives. Deleting each missing bit needs a distinct witness. Adding any missing bit needs a further group disjoint from the target. Query each singleton in the missing set and the nonempty complement, stopping at a mismatch.

These are minima over trees for each fixed target. At positive width a single question tests the empty missing set, even though a fixed menu that recovers all patterns requires all singletons. The Lean construction uses classical branching on answers. Costs count questions only. No bound on word length, elapsed time or randomized procedures follows here. Graph projections in the tests are synthetic.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchAdaptive.law
python3.13 -B research/lean/historybranchadaptive_controls.py
```
