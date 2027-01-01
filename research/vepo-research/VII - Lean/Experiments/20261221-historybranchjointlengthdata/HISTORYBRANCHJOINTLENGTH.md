# Shortest single query for a specified missing shortcut

```lean
import BranchJointLength
open Envelope Envelope.HistoryBranchJoint
#eval (HistoryBranchJoint.probe (point (⟨1,by decide⟩ : Fin 4))).length
#check HistoryBranchJoint.neededGap
#check HistoryBranchJoint.enoughGap
#check HistoryBranchJoint.weight
#check HistoryBranchJoint.shortest
#check HistoryBranchJoint.exactSize
```

Suppose n ≥ 2 and the target has only shortcut i missing. All subsets are possible competitors. Use the joint observation of HISTORYBRANCHJOINT.md. For a legal word let d be the tip count minus the combined hub and stem counts, using ordinary integer subtraction.

A single word recognizes this target exactly when it omits the root and satisfies

- The multiplicity of leaf i is positive and strictly below d.
- Every other leaf occurs at least d times.

Indeed, every leaf must occur. A superset with another missing bit must be rejected, so the target must pass the strict raw test. This forces the root to be absent. The other singletons share the reduced verdict, so each must fail the raw test. Conversely these tests exclude any other nonempty missing set, and the empty set differs after reduction.

Thus d ≥ 2 and at least two tips are required. The minimum length is **2n+1**. Every shortest word has one copy of leaf i, two copies of each other leaf and two tips. Every ordering works. Longer words meeting only these lower bounds can fail, for example by inserting a hub at the minimum.

At width one, the pair [2,4] separates the two patterns. Even for larger widths, if only singleton patterns compete, the expected missing leaf and the tip suffice. Adding another missing shortcut is then an excluded alternative. The full-cube assumption matters. These results concern a single word. Multiple questions can have smaller total length.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchJoint.exactSize
python3.13 -B research/lean/historybranchjointlength_controls.py
```
