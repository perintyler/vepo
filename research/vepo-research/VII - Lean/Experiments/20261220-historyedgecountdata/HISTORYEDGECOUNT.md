# Comparing parent-closed histories with the fewest paired probes

```lean
import EdgeCountLaw
open Envelope Envelope.HistoryEdgeCount Transcript
#check law
#check exampleLaw
#eval HistoryEdgeCount.pairs [5,1,8]
#eval (trace (joint (fun q => q.1.1) (fun q => q.1.1))
  (HistoryEdgeCount.scan (HistoryEdgeCount.pairs [5,1,8]))).length
```

For n visible sites, the exact deterministic worst case is n(n−1) paired attempts. Each attempt chooses a pair and any positive length separately on each history. Both raw winner IDs arrive before the next attempt. Assume the same known exposed IDs and numeric bound, no losses, a fresh extension per probe, and boxed DAGs with visible sets closed under parents. The goal is full substitutability.

The executable scan uses the short edge test in HISTORYCLOSED.md on both histories. It compares whether each reply equals the destination site and stops at the first disagreement. Scanning [5,1,8] takes six attempts on two empty graphs.

To prove optimality, run any valid tester on two empty graphs. Every distinct ordered pair must occur on the second side of that transcript. If one is missing, insert that arc on the second graph. No query elsewhere can return a changed ID. The original accepting transcript survives on a pair of inequivalent graphs. This lower bound allows arbitrary positive lengths, different questions on the two sides and adaptation across attempts.

Cost counts paired attempts only. The theorem assumes valid reply functions. It excludes materialization cost and the use of other graph data such as stored parent lists or reachability.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryEdgeCount.law
python3.13 -B research/lean/historyedgecount_controls.py
```

Controls feed Lean traces with independently evaluated chain replies on small and ranked graphs. Graph changes are simulations.
