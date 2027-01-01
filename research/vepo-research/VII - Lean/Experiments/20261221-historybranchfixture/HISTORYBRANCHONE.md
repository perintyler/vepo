# Read every shortcut using one shared new vertex

```lean
import BranchRead
open Envelope Envelope.HistoryBranchOne
#eval (add 3).parents 5
#eval (List.finRange 3).map readWord
#check HistoryBranchOne.safe
#check HistoryBranchOne.result
#check HistoryBranchOne.withoutRepeat
#check HistoryBranchOne.law
```

Use the rooted graphs of HISTORYBRANCHES.md with at least one leaf. Append a single vertex f numbered n+2 with parents leaf 2 and root 1. This extension depends only on n. To read leaf i, query [i,0,f,f].

| Candidate | With i → 1 | Without i → 1 |
| --- | --- | --- |
| Hub 0 | 5 | 5 |
| Root 1 | 4 | 5 |

Including the hub excludes every other candidate. The lower ID wins a tie. Agreement on these n root verdicts is equivalent to full substitution inside the family. At n=0 the equivalence is vacuous, and the extension is only certified legal for n positive.

Dropping the second f gives the hub at score three in either case. This control concerns the displayed word. For i other than 2 even [i,f] reads the bit in the bounded checks. The fixture uses ranked IDs and a synthetic append. No claim about how a native command handles repetitions follows.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchOne.law
python3.13 -B research/lean/historybranchone_controls.py
```
