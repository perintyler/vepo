# How many grouped answers identify a history?

```lean
import GroupLaw
open Envelope Envelope.HistoryGroupPanel
#eval (List.range 5).map (label (design 4 2 id))
#eval (List.range 5).map (label (design 4 3 id))
#check HistoryGroupPanel.separates
#check HistoryGroupPanel.law
```

Use the reference and the n single-edge alternatives of HISTORYCORPUSDAG.md. Each operation can check any fixed subset of pair observations. All operations are ready. A verdict fails exactly when the group contains the lone changed pair. Record the failing operations for each alternative as a column of bits. The reference column is zero.

A given menu identifies every history precisely when the alternative columns are nonzero and pairwise distinct. Some menu of m operations works exactly when n+1 ≤ 2^m. Empty and repeated groups are allowed. Use operation j for the pairs whose positive indices have bit j set. In the example two answers give [0,1,2,3,0]. Three give [0,1,2,3,4].

The more general design realizes any assigned numbers below 2^m up to equality. Flip each bit that is set on the reference, making its column zero. See HISTORYCORPUSGROUPCACHE.md for the use of this normalization.

The count concerns returned verdicts. Group construction, pair tests and scheduling costs are outside the theorem. No guarantee for arbitrary DAG families or unavailable groups follows.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryGroupPanel.law
python3.13 -B research/lean/historycorpusgroups_controls.py
```
