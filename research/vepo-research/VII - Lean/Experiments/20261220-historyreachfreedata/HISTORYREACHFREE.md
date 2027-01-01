# Can raw chain IDs replace visible reachability?

```lean
import ReachFreeLaw
open Envelope Envelope.HistoryReachFree
#check rawKey
#check closedKey
#check invisible
#check gap
#check anyLength
```

Use the raw sweeps in HISTORYUNKNOWN.md. Draw an arrow from x to y when the old winner on [x,y] is y. Every such arrow certifies reach in a DAG. If visible reachability is the reflexive transitive closure of these arrows on each history, the covered sweeps alone characterize agreement under all continuations of the distinct pair pattern. Direct edges always give arrows, so this holds whenever every parent of a visible site is visible.

Without that condition, the uniform result over arbitrary exposed sets of finite DAGs is sharp. A sweep length sufficient for the pair pattern exists precisely when the common shortest-distance ceiling C is at most one. At C = 2 even unbounded sweeps can miss a reach change.

Expose 1 and 3. Keep edges 3→0, 3→2 and 1→0. Add 2→1 to just one graph. Then 3 reaches 1 in only that graph. Site 0 wins on [3,1] at cost two in both. The new candidate 1 loses the ID tie. Both orientations and both self-pairs have identical raw probes for every length. The ordered maximal list distinguishes the histories.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryReachFree.anyLength
python3.13 -B research/lean/historyreachfree_controls.py
```

Finite controls include every labeled DAG on two through four vertices, plus acquired ranks and a simulated deletion.
