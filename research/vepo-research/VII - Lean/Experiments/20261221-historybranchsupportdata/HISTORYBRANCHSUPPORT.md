# Which acquisitions force complete recognition at hits?

```lean
import PoolSupportLaw
open Envelope Envelope.HistoryBranchPool Envelope.HistoryBranchSupport
#eval (sparse (fun _ : Fin 3 => true) ⟨0,by decide⟩).map (fun g => HistoryGroupPanel.pack g)
#check HistoryBranchSupport.counter
#check HistoryBranchSupport.tops
#check HistoryBranchSupport.exact
#check HistoryBranchSupport.checked
```

Use the groups in HISTORYBRANCHPOOL.md. A menu is faithful on the corpus when it distinguishes every successful hit pattern from every other distinct successfully acquired pattern. Full recognition requires the distinction even against alternatives outside the corpus.

Fix a coordinate i. Compare demanded patterns by inclusion of the positive coordinates left after ignoring i. For every maximal pattern under this comparison, check that flipping bit i alone produces a successful acquisition. Repeat for every i.

This condition is necessary and sufficient for corpus faithfulness to imply full recognition at all demands for **every** menu. A group separating a maximal pattern from its flip also isolates i for every smaller demand. Thus a single acquisition can serve several demands. The condition does not force a particular menu to fail when the check fails.

For the converse, suppose a maximal pattern lacks its flip. Use all singleton groups except i. Pair i with each other positive coordinate of that pattern. This misses the required flip. The only possible collisions differ solely at i and contain all those other positives. Maximality rules out any such collision involving a hit and an acquisition. The example returns the masks [2,4,3,5].

With known support and fixed observation labels, checked combines faithful group comparisons and all-budget transfer. The comparison itself uses the computed answer lists. This result assumes the disjointness operation above. It is independent of any native cache policy.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchSupport.exact
python3.13 -B research/lean/historybranchsupport_controls.py
```
