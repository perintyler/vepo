# A single comparable pair forces full unary width

```lean
import SingleWidth
open Envelope Envelope.HistorySingle
#eval realizes [0,0,1,2,3,4,5] (probe 6)
#eval realizes skew (probe 3)
#eval realizes [0,1,2,0,1,2] (probe 3)
#check raw
#check byProbe
#check full
#check beyond
#check family
```

The results are false, false and true. For a pattern of width r, the probe assigns one of its r places to site 1 and the others to site 0. The Boolean tests whether any map of the raw input produces proportional counts. It may merge distinct classes. All copies of a class must map to the same site.

## The threshold

Assume a common cap of at least two old exposed sites, a pattern of width at least three, and no raw map attaining the probe proportions. For the singleton policy tested against itself with at most one parent per fresh vertex on both sides, universal transfer over bounded unit rows holds exactly when the fresh source budget reaches r. The target has no fresh budget. Width failing to divide length suffices, covering every pattern with one duplicated class and all others single. This includes widths three, four and six, left open by the [dense construction](HISTORYSHARP.md).

Counts 4,1,4 at length nine give another example. No group has total three. By contrast, the final call has a raw proportional assignment. A true return leaves the threshold undecided by this theorem.

## Why comparability matters

The old witness has an expensive path from 0 to 1 on both sides. In a maximal query projecting to both sites, any entry reaching 0 also reaches 1. Thus the old label 1 cannot survive. Site 0 must occur at least twice after projection, preventing old label 0 from surviving either. A nonempty proportional projection requires at least r entries, all fresh. Keeping repeated maximal IDs would invalidate that count. Maximal reduction in the model first deduplicates the named input.

## Replay

```sh
python3.13 -B research/lean/library.py check Envelope.HistorySingle.family
python3.13 -B research/lean/historysingle_controls.py
```

The formal witness uses abstract rows. The independent finite controls compare two DAGs related by a hidden deletion. A disposable Vepo fixture supplies ranks for a separate input check.
