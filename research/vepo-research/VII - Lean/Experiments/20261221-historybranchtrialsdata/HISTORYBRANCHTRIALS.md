# Trading one common extension for separate experiments

```lean
import BranchTrialsLaw
open Envelope Envelope.HistoryBranchTrials
#eval (arm (⟨0,by decide⟩ : Fin 2)).parents 4
#eval (arm (⟨1,by decide⟩ : Fin 2)).parents 4
#check HistoryBranchTrials.coverage
#check HistoryBranchTrials.allBits
#check HistoryBranchTrials.law
```

Choose at most m trials in advance. Each starts at the original history. Within each trial, append at most d vertices and use at most k parent entries per new vertex. Compare winning IDs on every reduced word. The winner is a common ancestor minimizing total distance, with lower ID winning ties.

| Leaf count | Fresh vertices per trial | Minimum trials if k ≥ 2 |
| --- | --- | --- |
| Zero | Any | Zero |
| Positive | Zero | Impossible |
| One | One | Impossible |
| Two or more | One | Two |
| Positive | Two or more | One |

At k below two, no trial list identifies a nonempty set of independent bits. For one fresh vertex per trial, combine the nonparent sets from qualifying trials in HISTORYBRANCHHIDDEN.md. Their union must include every leaf. Two trials with different singleton leaf attachments and the root suffice when n ≥ 2. The example uses parents [2,1] and [3,1] separately. For a single common extension see HISTORYBRANCHREDUCED.md.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchTrials.law
python3.13 -B research/lean/historybranchtrials_controls.py
```
