# Check a repair against a fixed cache policy interface

```lean
import ColdRepairCases
open Envelope Envelope.HistoryColdRepair
#eval status hidden 1
#eval status shown 1
#eval (conflict (some false) tiny hidden HistoryGroupPanel.pack 1).map HistoryGroupPanel.pack
#check HistoryColdRepair.joint
#check HistoryColdRepair.law
#check HistoryColdRepair.certified
#check HistoryColdRepair.banned
#check HistoryColdRepair.impossible
```

Start with the budget solver in HISTORYBRANCHBUDGETREPAIR.md. Hold the observation label and key map fixed. Demand both universal menu recognition at the chosen interface and existence of a cache policy obeying the entry and byte limits. Each added acquisition is a separate successful singleton with no hit. The two budgets count different things.

The least recognition repair is contained in every successful extension. Policy feasibility is inherited by restriction to fewer traces. Consequently a solution exists exactly when the acquisition budget suffices and that least repair admits a policy. The executable accept test combines three checks.

1. The recognition solver succeeds.
2. The original corpus admits a policy at the given capacity.
3. Each proposed acquisition passes the two label conditions in HISTORYCOLDGUARD.md.

These failures can overlap. If conflict returns a mask, that acquisition is necessary and forbidden. Increasing either budget cannot fix this. A generic rejection can also reflect a budget that is too small. When the recognition budget falls short, only its reported prefix is scanned for conflicts.

In tiny the only pattern acquired and hit is 0 at width one. Pattern 1 is mandatory. With elapsed length as the label, the original hit requires 0 at cut one. A new singleton at 1 can end with at most 1. The label conflict rules out any joint repair at every capacity and budget. Distinguishing those endpoints instead makes all three tests pass with one additional acquisition and room for one key. This theorem fixes all labels across extensions. Allowing the observer to change requires separate analysis.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryColdRepair.casesLaw
python3.13 -B research/lean/historycoldrepair_controls.py
```
