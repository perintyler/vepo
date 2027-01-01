# Recover every shortcut after ordered reduction

```lean
import BranchPairRead
open Envelope Envelope.HistoryBranchPair
#eval (attach 3).parents 5
#eval (attach 3).parents 6
#eval (List.finRange 3).map pairWord
#check HistoryBranchPair.valid
#check HistoryBranchPair.reduced
#check HistoryBranchPair.best
#check HistoryBranchPair.law
```

Start with HISTORYBRANCHES.md. Add a child a of hub 0. Add a second site b with parents a and root 1. Both new sites are fixed across all shortcut choices. The example has three leaves, a=5 and b=6.

For each leaf i ask [i,b]. Neither site reaches the other, so ordered reduction leaves the question unchanged. The only common candidates are hub and root. The hub scores three. The root scores two if i has the shortcut and three otherwise, losing a tie by ID. Agreement on the n reduced root verdicts therefore characterizes substitution for this family.

The two added sites are an upper bound. A separate control tries all single new parent sets for one through four leaves and checks reduced winners on subsets of sites. None distinguishes all shortcut sets. The bounded check alone gives no universal lower bound.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchPair.law
python3.13 -B research/lean/historybranchreduced_controls.py
```
