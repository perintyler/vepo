# Shortening the replay

Use `compact k T S` to test whether agreement on the source list T forces agreement on the target list S at a cap of k exposed old IDs. A successful implication returns `none`. Otherwise the [ten fields](HISTORYREPLAY.md) give a pair of old DAGs separated by one edge deletion and a common future that shows the target failure. The selected image has the shortest length possible at this cap. The original target word may be longer.

```lean
import TipsLaw
open Envelope.HistoryTips
#eval compact 2 [[0,0,1]] [[0,1,2],[0,0,0,1]]
#eval compact 3 [[0,0,1]] [[0,1,2],[0,0,0,1]]
#check best
#check Output
#check law
```

The examples have shortest image lengths four and three respectively. The replay uses two and three fresh rows respectively. Minimizing length and minimizing fresh rows are separate questions.

## Why the shorter schedule works

Use one fresh ID for each distinct original symbol. First append the omitted symbols as parentless vertices. Append each retained tip with its assigned old ID as parent. The first retained tip also has all omitted vertices as parents. Every fresh parent is parentless. This can require many parents on a single append.

When observing the maximal word, the dropped symbols disappear and each retained symbol contributes its first occurrence. A raw comparison keeps all repetitions. In either chosen comparison, at least two distinct tips participate. No fresh candidate can be common to them all. Each position pays exactly one extra step to every feasible old candidate. This preserves the order by score and ID, including ties and absence, even if the assignment merges old entry IDs.

One repeated tip alone would win at cost zero. Also, an arbitrary old pair can differ only in scores. For example, lengthening one branch to a single shared root by one edge leaves that root the winner for the two distinct branches even after adding tips. The construction works here because the solver's old pair already changes a winning ID.

## Reproduction

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryTips.law
python3.13 -B research/lean/historytips_controls.py
```

On two words formed from Vepo fixture ranks, the earlier schedules used 13 and 12 rows. The shorter versions used four and three. The solvers can rename an image differently. For direct comparison the controls also reconstruct the earlier continuation on exactly the same image and old graphs. The graph and query calculations are independent model checks. The native fixture supplies names and a small parent relation.
