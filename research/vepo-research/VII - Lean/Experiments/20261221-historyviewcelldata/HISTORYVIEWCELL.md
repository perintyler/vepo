# Which inputs are mandatory for validation against identity?

```lean
import ViewCellExample
open Envelope Envelope.HistoryAdaptiveCell
#check HistoryAdaptiveCell.law
#check HistoryAdaptiveCell.intersection
#check HistoryAdaptiveCell.least
#check HistoryAdaptiveCell.minimumExists
#check HistoryAdaptiveCell.examplePair
```

Assume decidable replies and one legal strategy identifying every input. Coordinate questions are optional. Fix the permitted hits and whether strategies must identify each permitted input. Call these inputs protected when identification is required. Compare the reader with identity in one fixed direction over all allowed trees.

Always sample all permitted inputs. For reader to identity, if any hit is permitted, also sample at least two distinct members of every nonsingleton class containing no protected inputs. For identity to reader, this second rule applies when at least two distinct hits are permitted. A class consists of all inputs giving the same answers to some legal question list as a chosen input. Include the empty list.

These rules are necessary and sufficient. When the second rule applies, the mandatory inputs beyond the permitted hits are exactly the additional endpoints of eligible two-element classes. Deleting any other single input from the cube still works. The resulting intersection of valid samples is defined noncomputably. A least sample under inclusion exists exactly when the intersection passes the rules.

A shortest valid list always exists. At width two, let every question reveal the whole input and permit only mask 1. In the unrestricted direction from reader to identity, sample 1 and any other input. Both [1,3] and [1,0] have minimum length two, yet their intersection fails. See HISTORYVIEWTRIPLE.md for the separate issue of comparing two readers.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdaptiveCell.examplePair
python3.13 -B research/lean/historyviewcell_controls.py
```
