# When does one joint observation suffice?

```lean
import BranchJointLaw
open Envelope Envelope.HistoryBranchJoint
#eval HistoryBranchJoint.probe (point (⟨0,by decide⟩ : Fin 3))
#check HistoryBranchJoint.agrees
#check HistoryBranchJoint.pair
#check HistoryBranchJoint.one
#check HistoryBranchJoint.succeeds
#check HistoryBranchJoint.law
```

On the same fixed two-site extension a word returns its ordered maximal sites, raw winning ID and reduced winning ID. Either winner may be absent. This is the full observation compared in Round 2. The theorem agrees identifies equality of these replies with Same. We ask whether a pattern equals a fixed target among **all** patterns. Each word costs one question.

| Target | Reduced only | Raw only | Joint |
| --- | ---: | ---: | ---: |
| Width zero | 0 | 0 | 0 |
| All present at positive width | 1 | 1 | 1 |
| All missing at positive width n | n | 1 | 1 |
| One missing, at least one present | 2 | 2 | 1 |
| k ≥ 2 missing, at least one present | k+1 | 2 | 2 |

Each entry is both the optimum on the target and the optimal worst-case number of queries for that target test. See HISTORYBRANCHADAPTIVE.md and HISTORYBRANCHRAWTEST.md.

The ordered reduction itself is constant across inputs for a fixed word. The two winners induce the two bits of HISTORYBRANCHRAW.md and HISTORYBRANCHCLASS.md. In a word identifying the target, all leaves and the tip must occur at positive width. Otherwise flipping the omitted coordinate goes undetected. A nonempty missing set that fails the raw threshold shares its outcome with the full set. One that passes shares its outcome with any singleton subset.

To test for a single missing shortcut, list all leaves once, repeat the expected present leaves and include two tips. The example yields [2,3,4,3,4,6,6]. The raw root verdict rules out every other missing coordinate. The reduced hub verdict rules out an empty missing set. Both matter. One word may contain many symbols.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchJoint.law
python3.13 -B research/lean/historybranchjoint_controls.py
```
