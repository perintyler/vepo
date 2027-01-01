# What can one arbitrary reduced query distinguish?

```lean
import BranchClassify
open Envelope Envelope.HistoryBranchClass
#eval HistoryGroupPanel.pack (extract 3 [2,0,6,2,1])
#check HistoryBranchClass.quiet
#check HistoryBranchClass.shape
#check HistoryBranchClass.readID
#check HistoryBranchClass.law
```

Work on the same fixed graph extension as HISTORYBRANCHWORD.md. A query is any list of old or appended IDs, including repetitions. Its answer gives the entire winning ID after ordered reduction, including the case of no winner.

If the tip is absent, removing it from the graph leaves just a unary extension and the answer is independent of the shortcut pattern. If the tip occurs, the reduced sites are the tip and the distinct queried leaves in their surviving order. Without leaves there is no winner. Otherwise the root wins exactly when every queried leaf has its shortcut. The only other possible winner is the hub.

Extract the set of queried leaves if the tip occurs, or the empty set otherwise. The example extracts mask 1. For any fixed word two answers agree if and only if their missing-shortcut sets give the same disjointness bit for this group. Different constant words may give different answers. Classifying equality lets the theorem cover all constant words too.

The raw winner can depend on multiplicities. Testing the raw version of the equivalence gives counterexamples. All fixture graph changes after reading the ranks are synthetic.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchClass.law
python3.13 -B research/lean/historybranchclass_controls.py
```
