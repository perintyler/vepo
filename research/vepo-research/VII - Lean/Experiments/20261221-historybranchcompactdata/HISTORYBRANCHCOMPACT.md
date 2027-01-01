# Check universal recognition without constructing the cube

```lean
import BranchCompactLaw
open Envelope Envelope.HistoryBranchCompact
#eval run HistoryBranchCorpus.sample
#eval run (seed (fun i : Fin 32 => decide (i.val = 0)))
#eval run (seed (fun _ : Fin 32 => false))
#check HistoryBranchCompact.coverage
#check HistoryBranchCompact.law
#check HistoryBranchCompact.ready
```

The outputs in order are reduced, joint and raw. A true flag means that for **every** legal word list, distinguishing each hit from every other successful entry suffices to identify that hit against the whole cube. Run this before computing an explicit missing list. For the definitions and fixed extension see HISTORYBRANCHHIERARCHY.md.

For a successful hit with k missing shortcuts, count distinct acquired patterns incomparable with it under inclusion. Call that number c. Exactly all incomparable patterns are present when

    c + 2^k + 2^(n−k) = 2^n + 1.

Each counted pattern belongs to the required set. Equal finite counts prove coverage. At width three, hit 1 requires incomparable patterns 2, 4, 6. Counting the three acquisitions 2, 2, 4 without deduplicating would hide the missing 6. Only successful acquisitions enter the test.

Raw also requires every one-bit flip. Joint requires each flip with a shared positive bit and, when there are hits, a witnessed flip from some hit per coordinate. Reduced checks only the flips at maximal projections. All tests iterate over supplied entries, hits and coordinates. Computing 2^n uses an integer with n + 1 bits. There is no full pattern-list allocation in run.

The seed example acquires a single hit and its one-bit neighbors. Reduced always passes there. Both other flags pass exactly when all coordinates of the hit agree, including the empty width. The controls exercise sparse cases through width 64. These are functional checks with no runtime bound.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchCompact.ready
python3.13 -B research/lean/historybranchcompact_controls.py
```
