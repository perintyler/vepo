# The smallest sufficient acquisition extension

```lean
import BranchAugmentLaw
open Envelope Envelope.HistoryBranchAugment
#eval (missing true HistoryBranchCorpus.sample).map HistoryGroupPanel.pack
#eval (missing false HistoryBranchCorpus.sample).map HistoryGroupPanel.pack
#check HistoryBranchAugment.law
#check HistoryBranchAugment.stable
#check HistoryBranchAugment.minimal
#check HistoryBranchAugment.unique
#check HistoryBranchAugment.least
```

Fix the patterns of successful hits D. Keep the original acquisitions A. For each pattern in the cube outside A, missing decides whether **every** sufficient extension with unchanged hits must acquire that pattern. The output has no duplicates. Acquiring the entire output suffices. The length is therefore the minimum number of new successful acquisitions. Order is immaterial and duplicates never reduce this minimum.

Raw uses every neighbor and every incomparable alternative of each hit. Joint uses the same rule away from pairs consisting of the empty set and a singleton i. For these pairs, check whether any hit has a positive bit outside i. If so, that hit already requires an i-flip, which covers this comparison too. Otherwise the only possible hits are the empty set and that singleton. If both are hits both are present. If only one is a hit the other is indispensable.

For the example in HISTORYBRANCHCORPUS.md, raw requires mask 0 and joint needs no additions. The add operation appends singleton traces of successful non-hits. The result addresses universal recognition at the fixed extension. It supplies no cache policy that necessarily produces those events. Failures cannot satisfy an acquisition obligation. Runtime includes a full cube scan.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchAugment.law
python3.13 -B research/lean/historybranchaugment_controls.py
```
