# Exactly which single appends expose the shortcuts?

```lean
import BranchRawLaw
open Envelope Envelope.HistoryBranchBias
#eval query (⟨1,by decide⟩ : Fin 3) 12
#check HistoryBranchBias.blind
#check HistoryBranchBias.reads
#check HistoryBranchBias.raw
```

Take the rooted family in HISTORYBRANCHES.md. Fix a common legal extension disjoint from all old sites with **at most one** fresh vertex. Its parent list can contain duplicates. Favors holds if a fresh vertex exists and its parents include root 1, exclude hub 0 and include at least one leaf.

If Favors holds, the fresh vertex reaches root in one step and hub in two. The query [leaf,0,fresh,fresh] reads the leaf bit for every leaf, including a direct parent. The example uses leaf 3 and fresh site 12.

Otherwise no word distinguishes any two shortcut patterns by the joint observation. When an old nonroot candidate competes with root, the hub can match or improve root cost and wins ties. A common fresh candidate in a nonempty word can occur only when every input is the fresh site. Paths to nonroot targets stay fixed. This covers the empty extension as well.

The joint observation contains the raw winner. HISTORYBRANCHHIDDEN.md explains what changes if the observer only sees the winning ID after reduction.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchBias.raw
python3.13 -B research/lean/historybranchbias_controls.py
```
