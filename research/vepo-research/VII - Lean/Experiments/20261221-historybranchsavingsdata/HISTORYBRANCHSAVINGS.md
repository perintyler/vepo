# Exact savings from joint observations

```lean
import BranchSavingsExact
open Envelope Envelope.HistoryBranchSavings
#eval (saved (ends 4)).map HistoryGroupPanel.pack
#eval (saved HistoryBranchCorpus.sample).map HistoryGroupPanel.pack
#check HistoryBranchSavings.creditedLaw
#check HistoryBranchSavings.difference
#check HistoryBranchSavings.low
#check HistoryBranchSavings.sharp
#check HistoryBranchSavings.achieves
```

Fix the corpus. Count the new distinct successful non-hit acquisitions needed to make every faithful menu recognize all successful hits against the entire cube. The joint list is contained in the raw list. Their length difference counts exactly the masks returned by saved. The maximum difference over all corpora is

| Width | Maximum |
| --- | --- |
| 0 or 1 | 0 |
| 2 | 1 |
| n ≥ 3 | n |

Every saved comparison joins the empty set to a singleton. If the empty pattern was never acquired, only that pattern can be saved. If it was acquired, only singletons can be saved. At width two every singleton also neighbors the full pattern, preventing savings of two.

For n ≥ 3, equality holds **exactly** when the distinct successful hits are the empty and full patterns and no singleton is a successful acquisition. Other successful acquisitions are allowed. A nonempty proper hit would make some singleton incomparable and force its acquisition under both rules. Conversely, a full hit requires all one-bit deletions from the full pattern, which supply all the joint flip witnesses. Those deletions may still have to be acquired. At n = 4 the example saves masks 1, 2, 4 and 8. The two-bit example saves 0.

At fixed hit set the updates theorem credits each previously required mask acquired successfully, once. For one distinct hit, creditedLaw subtracts exactly those acquired alternatives from the formula in HISTORYBRANCHSIZE.md. A failed event, a repeated acquisition or an unrelated mask cannot earn additional credit. The bound is on acquisitions in the abstract extension test. No claim about the cost of implementing the joint interface in Vepo follows.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchSavings.sharp
python3.13 -B research/lean/historybranchsavings_controls.py
```
