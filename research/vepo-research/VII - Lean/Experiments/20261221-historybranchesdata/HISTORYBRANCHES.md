# Identical old winning IDs can hide independent shortcut bits

```lean
import BranchLaw
open Envelope Envelope.HistoryBranches
#eval (List.finRange 3).map (price (fun q => q.val==1))
#check HistoryBranches.reaches
#check HistoryBranches.old
#check HistoryBranches.valid
#check HistoryBranches.exposes
#check HistoryBranches.law
```

Expose all vertices. Hub 0 points to root 1. Each of n leaves, numbered 2 through n+1, points to the hub. A leaf may also point directly to the root. All edges cost one. Every site reaches the root, every edge goes to 0 or 1 and there is no directed cycle.

Changing any set of shortcuts preserves reachability and all old winning IDs, even for repeated sites. If the root is queried, only it can win. Otherwise the hub can match or improve the root's cost whenever a nonroot candidate exists. The hub wins ties. Distances to nonroot candidates are unchanged. Reversing the hub and root order breaks the argument for two distinct leaves with shortcuts.

The old score on a leaf paired with root 1 is one with its shortcut and two without. The example gives [2,1,2]. A legal continuation with a threshold of one exposes each bit through a winner. Thus substitution is equivalent to equality of the shortcut sets within the family. This is a distinction between the old winning ID and the old score. HISTORYBRANCHONE.md gives one common extension.

The fixture projects an actual chain and adds a synthetic shortcut. The graph interfaces, probes and words are mathematical models.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranches.law
python3.13 -B research/lean/historybranches_controls.py
```
