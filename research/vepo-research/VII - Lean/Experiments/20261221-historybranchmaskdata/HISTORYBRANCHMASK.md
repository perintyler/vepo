# Hiding one pair across the whole family

```lean
import BranchMaskedMenu
open Envelope Envelope.HistoryBranchMask
#eval (cube 3).map HistoryGroupPanel.pack
#check HistoryBranchMask.context
#check HistoryBranchMask.forced
#check HistoryBranchMask.safe
#check HistoryBranchMask.law
```

Two incomparable missing sets, or two sets differing in one coordinate and sharing a missing shortcut, can be the only distinct patterns agreeing on a single fixed menu. This strengthens the target-specific result of HISTORYBRANCHLOCAL.md. Every word in the menu preserves the desired equality even with joint answers. Every other unequal pair is separated even by raw answers alone.

First consider two inputs no such word separates. Pair tests force them to change the same coordinates as the desired pair. Their common coordinates may still be wrong. Use an asymmetric list of leaves with counts 1 or 2 on the desired pair and different positive counts 1 and 2 on the other pair. For a swap, repeat one of two opposite coordinates. For a one-bit difference, include a shared positive coordinate.

Now add two copies of a shared coordinate whose value is wrong. Place the tip count at 2 or 4 so the threshold splits the other pair and keeps the desired pair together. Positive counts keep the disjointness bit fixed. This forces all shared coordinates to agree with the desired context.

The theorem uses classical choice, selecting at most one witness for each ordered pair. It is an existence proof. The controls use a separate explicit collection of short scans. They test projected ranks on synthetic graphs.

One-bit differences from the empty missing set are excluded here. In the joint model any word that hides this difference must also hide every parallel flip of that coordinate. A comparable nonadjacent pair necessarily shares its answer throughout its inclusion interval.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchMask.law
python3.13 -B research/lean/historybranchmask_controls.py
```
