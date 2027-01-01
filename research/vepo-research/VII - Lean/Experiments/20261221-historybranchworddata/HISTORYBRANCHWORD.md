# One reduced word for each nonempty group

```lean
import PoolWordLaw
open Envelope Envelope.HistoryBranchWord
#eval sites ([⟨0,by decide⟩,⟨2,by decide⟩] : List (Fin 3))
#check HistoryBranchWord.unchanged
#check HistoryBranchWord.winner
#check HistoryBranchWord.wordTest
#check HistoryBranchWord.support
#check HistoryBranchWord.checked
```

Use the common two-site extension in HISTORYBRANCHREDUCED.md. To test a nonempty group of r leaves, query each selected leaf once followed by the fresh tip. The example yields [2,4,6]. The sites are pairwise incomparable, so the word survives ordered reduction unchanged.

The hub costs r+2. The root costs r+1 plus the number of missing shortcuts among these leaves. It wins exactly when every selected shortcut is present. The hub wins ties.

For the disjointness answer of HISTORYBRANCHPOOL.md, use **a positive bit for a missing shortcut**. This complements the input graph representation. The empty group is accepted by convention. Its one-site word has no winner. This construction does not equate the same query on the original and complemented graphs.

Two patterns agree on all selected group outcomes exactly when the corresponding computed profiles agree. The required support test and directed transfer criterion in HISTORYBRANCHSUPPORT.md therefore carry over. The transfer checker uses Boolean profiles, with their correspondence proved for these graphs. A single returned ID can still require a long word and many distance computations. Projected fixtures do not certify Rust behavior.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchWord.checked
python3.13 -B research/lean/historybranchword_controls.py
```
