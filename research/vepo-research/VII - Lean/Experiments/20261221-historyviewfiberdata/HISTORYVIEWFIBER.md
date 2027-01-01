# Adaptive validation with arbitrary extra questions

```lean
import ViewFiberLaw
open Envelope Envelope.HistoryAdaptiveFiber
#check HistoryAdaptiveFiber.refineClass
#check HistoryAdaptiveFiber.cut
#check HistoryAdaptiveFiber.test
#check HistoryAdaptiveFiber.law
#check HistoryAdaptiveFiber.direction
```

The coordinate read requirement says the designated question for bit i gives equal replies exactly when that bit agrees. Other legal questions may partition the patterns arbitrarily. The adaptive validation laws use decidable reply equality. The two-element class test and the refinement lemma do not need that instance.

For distinct x and y, ask whether each other input z has a legal question on which x and y agree and z differs. The question may depend on z. If the answer is yes, concatenate the witnesses. This makes the class containing x exactly {x,y}. An adaptive continuation can distinguish every input outside that class, preserving just its collision.

Conversely, start with any nonsingleton class containing x. If two other patterns remain, they differ in a bit. Reading that coordinate keeps one of them with x and excludes the other. A smallest nontrivial refining class thus consists of x and one companion. The original companion can change.

Use these two-element classes as the required pairs in HISTORYVIEWADAPTIVE.md. This characterizes validation against identity in both directions. Changing between allowed strategies of one interface uses the forward criterion. For different interfaces use the forward source and reverse destination criteria together, as in HISTORYVIEWMIXED.md. These statements assume full ordered reply keys. The next guide, HISTORYVIEWTRIPLE.md, explains executable finite question lists.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdaptiveFiber.direction
python3.13 -B research/lean/historyviewfiber_controls.py
```
