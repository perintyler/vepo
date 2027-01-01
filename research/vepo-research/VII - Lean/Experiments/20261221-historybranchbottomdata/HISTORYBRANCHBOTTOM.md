# Which single collision can a menu hide?

```lean
import BranchEdgeLaw
open Envelope Envelope.HistoryBranchEdge
#eval rawEdge (⟨0,by decide⟩ : Fin 3)
#check HistoryBranchEdge.parallel
#check HistoryBranchEdge.isolate
#check HistoryBranchEdge.rawLaw
#check HistoryBranchEdge.law
```

Work among all subsets of missing shortcuts on n leaves in the fixed graph extension. Ask whether one legal list of words can leave precisely two distinct patterns sharing a signature and distinguish all other pairs. The whole list defines the signature. Individual words can have many more collisions.

| Pair | Raw | Joint |
| --- | --- | --- |
| Incomparable | Yes | Yes |
| Single change with a shared missing shortcut | Yes | Yes |
| Empty missing set and a singleton | Yes | Only at width one |
| Comparable with multiple changes | No | No |

The first two rows follow from HISTORYBRANCHMASK.md. The last follows from constancy along intervals. The third explains why a single comparison can replace several in a shared menu.

For the raw menu hiding the empty set and singleton i, ask each other coordinate j on its own with one tip. Also ask i and j with two tips. If j is missing, the second answer reveals i. Only the all-present context outside i leaves i undetermined.

For joint replies the reduced component immediately reveals whether the missing set is empty on the selected leaves. To hide that exceptional pair a menu must therefore leave i unqueried in every word containing the tip. This hides every flip along i. At width one there is just one pair, so the empty list suffices.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchEdge.law
python3.13 -B research/lean/historybranchbottom_controls.py
```
