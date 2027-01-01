# What must an acquisition corpus cover?

```lean
import BranchCorpusStrict
open Envelope Envelope.HistoryBranchCorpus
#eval (Cache.Numbering.hits sample).map HistoryGroupPanel.pack
#eval (Cache.Support.entries sample).map HistoryGroupPanel.pack
#check HistoryBranchCorpus.rawLaw
#check HistoryBranchCorpus.law
#check HistoryBranchCorpus.checked
#check HistoryBranchCorpus.checkedRaw
#check HistoryBranchCorpus.strict
```

Take a finite corpus of event lists. Let D contain the patterns of successful hits and A the patterns of all successful acquisitions. Each hit is also an acquisition. Failed acquisitions contribute to neither set. Use one common menu of supported words on the fixed two-site family. A pattern represents the set of missing shortcuts.

A menu is faithful when each member of D has a different reply list from every other distinct member of A. Full recognition compares each member of D to the entire cube. The following support requirements are necessary and sufficient for faithfulness to imply full recognition for **every** menu.

| Obligation | Raw winners | Joint observations |
| --- | --- | --- |
| Alternative incomparable with a hit | Acquire it | Acquire it |
| One flip from a hit with shared missing coordinate | Acquire it | Acquire it |
| Empty set versus singleton i, with one endpoint a hit | Acquire both | Witness an i-flip between some hit and some acquisition |

Each required comparison can be hidden alone except for the exceptional joint case. There, hiding the comparison hides every parallel flip. Conversely, skipping i altogether hides just those flips. Comparable changes farther away are covered by the first step toward the alternative. See HISTORYBRANCHBOTTOM.md.

The example has successful hit masks [1,3], successful entries [1,3,2,1,3] and one error. Mask 0 was never acquired. The raw condition fails for the comparison of 1 with 0. The joint condition holds because 3 versus 2 witnesses the same flip. Lean verifies this strict difference.

For each supported word, rawBit computes the raw equality class from occurrence counts. bothBits adds the disjointness verdict. Under the corresponding support condition, checked and checkedRaw equate faithfulness together with all-budget directed preservation to full recognition together with a finite label comparison. Keep the observation labels fixed on the original trace cuts, with decidable equality on their outputs. The support converse concerns recognition. Preservation alone may need less.

The sample, comparison tests and synthetic rank projections do not establish native cache behavior.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchCorpus.strict
python3.13 -B research/lean/historybranchcorpus_controls.py
```
