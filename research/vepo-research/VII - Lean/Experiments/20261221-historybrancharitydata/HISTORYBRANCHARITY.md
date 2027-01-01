# How many new vertices and parents can change the observation?

```lean
import BranchBudget
open Envelope Envelope.HistoryBranchLimit
#check HistoryBranchLimit.reductions
#check HistoryBranchLimit.unary
#check HistoryBranchLimit.law
#eval (HistoryBranchOne.add 2).parents 4
```

The joint observation consists of the ordered maximal sites, the winning ID on the original word and the winning ID after reduction. The latter removes duplicates and any site reachable from a distinct input. A word of length below two has no winning ID in this model.

For any two rows with equal reachability among exposed sites, common separate extensions preserve the ordered reduction. If all old words also agree on their winning IDs, every separate extension with at most one parent per fresh site preserves the entire observation. This applies to arbitrary chains and includes parentless vertices.

Now restrict the old histories to HISTORYBRANCHES.md. Allow at most d new vertices and at most k entries in each new parent list. The joint observations agree on all supported words after all legal common extensions iff at least one of these conditions holds.

- d is zero.
- k is at most one.
- Both histories have exactly the same shortcuts.

For the separating extension see HISTORYBRANCHONE.md. The raw winner alone suffices. This distinction may disappear after ordered reduction. For example [2,0,f,f] reduces to the single fresh site f. HISTORYBRANCHREDUCED.md gives a different extension that works with only reduced winners.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchLimit.law
python3.13 -B research/lean/historybrancharity_controls.py
```
