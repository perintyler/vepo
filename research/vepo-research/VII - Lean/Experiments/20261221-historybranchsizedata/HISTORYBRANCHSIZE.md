# How many more acquisitions does one hit require?

```lean
import BranchSizeLaw
open Envelope Envelope.HistoryBranchSize
#eval totals (fun i : Fin 6 => decide (i.val = 0))
#eval totals (fun _ : Fin 6 => false)
#check HistoryBranchSize.box
#check HistoryBranchSize.count
#check HistoryBranchSize.law
#check HistoryBranchSize.gap
```

Suppose there is one distinct successful acquisition and it occurs as a hit. Repetitions, failed acquisitions and non-hit acquisitions of that same pattern are allowed. Write n for the number of leaves and k for the number of missing shortcuts. The three outputs are the minimum numbers of **new distinct successful acquisitions**, keeping the hit set fixed, for the universal recognition test of HISTORYBRANCHHIERARCHY.md.

| Interface | Required alternatives | Count |
| --- | --- | --- |
| Reduced | All single flips | n |
| Joint and raw | All single flips and all incomparable masks | n + 2^n + 1 − 2^k − 2^(n−k) |

The single hit is the only possible witness for each joint flip. Its subsets and supersets have sizes 2^k and 2^(n−k), intersecting only at the hit. Every flip lies in one of those two sets. Every incomparable alternative lies outside both. The proof counts these sets by enumerating a cube with some coordinates fixed.

The examples return [6,37,37] and [6,6,6]. For k = 1, the joint and raw excess over reduced is 2^(n−1) − 1. At n = 1 that excess vanishes. At n = 0 all three counts are zero. This measures acquisition coverage for every possible menu. The cost of a particular identifying menu is a separate question, covered in HISTORYBRANCHTRADE.md.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchSize.law
python3.13 -B research/lean/historybranchsize_controls.py
```
