# Replaying a failed implication on the original query

The [solver](HISTORYSOLVER.md) finds an uncovered image v. To see why that matters for the original equality pattern, recover the word in the target list, the selected face and a consistent assignment giving exactly v. Then build one legal future shared by both printed histories.

```lean
import ReplayLaw
open Envelope Envelope.HistoryReplay
#eval run 2 [[0,0,0,1]] [[0,1,2,3]]
#eval run 2 [[0,0,0,1],[0,1,2]] [[0,1,2,3]]
#check law
#check changes
```

The arguments are cap, source list and target list. Implication holds exactly when the result is `none`. On failure the tuple contains, in order,

1. Exposed old IDs
2. Old edges with the designated edge
3. Old edges after deleting it
4. Fresh IDs paired with parent lists
5. Original target word
6. Selected face
7. Named original query
8. Named comparison word
9. A flag choosing the raw comparison when true and the maximal comparison otherwise
10. The old ID picked on the indicated comparison in the first history only

Edges point from a child to a parent. The numeric names in field 5 describe an equality pattern. They need no relationship to the old IDs. Field 7 names each original symbol by its own fresh tip. Tips remain distinct even when their assigned old IDs coincide.

The continuation includes a new competitor with a carefully selected cost. Omitted symbols get fresh roots dominated by one retained tip. This avoids introducing extra old routes from that tip. For a proper selection, the maximal-word operation in both histories now produces exactly field 8. The continuation and output naming are shared between the two graphs.

The proof covers the legal future, exact membership of the parent table, and the returned ID difference on the indicated arm. The record omits the proof object and the internal naming function. It makes no minimality claim. Controls independently check the printed order and execute both comparisons, including a maximal-only failure. Ranks from the fixture serve as labels for these modeled queries. They do not establish native replay of arbitrary abstract IDs.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryReplay.law
python3.13 -B research/lean/historyreplay_controls.py
```
