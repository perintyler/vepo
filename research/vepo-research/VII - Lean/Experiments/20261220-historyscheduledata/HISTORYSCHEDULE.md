# Processing the replay one append at a time

Read the fourth field of the [replay record](HISTORYREPLAY.md) in its printed order. Start with just the exposed old IDs. Every row has a new ID and a list of parents that are already available. Append the row and make its ID available. The printed ID lies above all vertices in either old box. The history proof uses abstract ordered names.

The order has three parts.

1. Append a fresh root for each original symbol omitted from the selection.
2. Append a common root and two chains in increasing order, with each parent preceding its child.
3. Append the selected tips in first-occurrence order. Each points to its assigned old ID and a chain vertex. The first selected tip also takes every omitted root as a parent.

Sorting the whole table by numeric ID can put an omitted root after its child. At cap two, use a source word with counts 3 and 1 and a target [4,0,1,2]. The solver selects [0,1,2]. The fresh tip for 0 needs the omitted root for 4 as a parent. That root has a higher number. The controls also check a relabeling for which numeric sorting happens to work.

## Size

Let d count distinct symbols of the original word w, and let m count positions of the selected face, including repeats when it is the raw word. The table has exactly d + 2m + 3 rows. This is at most 3 times the length of w plus 3. The construction attains that bound on raw all-distinct examples. Other constructions may use fewer rows. The cap on exposed old IDs does not restrict the number of fresh vertices.

```lean
import ScheduleReplay
open Envelope.HistorySchedule
#check Ready
#check ready
#check eachOnce
#check count
#check law
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistorySchedule.law
python3.13 -B research/lean/historyschedule_controls.py
```

A separate validator scans the printed prefixes and rejects mutations. The Vepo fixture supplies rank names. It does not execute the arbitrary abstract append requests.
