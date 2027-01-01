# A diagnostic using only acquired neighbors

```lean
import BranchBoundaryLaw
open Envelope Envelope.HistoryBranchBoundary
#eval reports simple
#eval HistoryBranchDiagnosis.report simple
#check HistoryBranchBoundary.width
#check HistoryBranchBoundary.fast
#check HistoryBranchBoundary.law
#check HistoryBranchBoundary.sound
#check HistoryBranchBoundary.necessary
```

For a failing interface, there is always an indispensable missing pattern **one flip from an acquisition**. A hit alone need not have such a neighbor. In simple, the hit is 1, its neighbors 0, 3 and 5 are all acquired, and the neighbor diagnostic reports [none, some 2, some 2] for reduced, joint and raw. The complement-first diagnostic reports 6 for the last two. Both 2 and 6 are indispensable.

Every flip obligation has an acquired anchor. For an incomparable alternative, first add a bit outside the hit. The resulting pattern shares a positive bit with the hit, so this step is required even under joint observations. Drop a hit positive. Now both directions of disagreement hold. Walk from this pattern to the complement of the hit, then reverse the walk from the desired alternative to that complement. Every intermediate is incomparable to the hit. The first missing pattern on this path is adjacent to an acquisition.

The search list contains n times the number of successful entries, counting duplicates. diagnose runs the compact check first and calls seek only if needed. same proves this preserves the result. fast proves the corresponding shortcut for the earlier complement-first algorithm. These statements give no bound on clock time. The search can still materialize a list and test many candidates against the corpus.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchBoundary.law
python3.13 -B research/lean/historybranchboundary_controls.py
```
