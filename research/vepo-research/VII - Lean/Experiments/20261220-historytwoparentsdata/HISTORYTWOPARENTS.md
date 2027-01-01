# Two parents change the five-site budget

```lean
import TwoParentsLaw
open Envelope Envelope.HistoryTwoParents
#check pool
#check result
#check law
#check contrast
```

Use the ranked line a→b→c→d→e of HISTORYSHORTCUTS.md, with arbitrary distinct shared IDs. An arrow goes from a vertex to a parent. Each site can have at most one additional forward parent beyond its consecutive parent. Under this promise, **five paired attempts suffice** for full substitutability. With unrestricted shortcuts six are necessary. On a longer line the same five-site test decides agreement of the six shortcut positions within any consecutive block of five.

## Branches

Use the direct edge tests of HISTORYCLOSED.md. Stop on any bit disagreement.

1. Test b→d. When present, b→e is impossible. Test a→c, a→d, a→e and c→e.
2. When b→d is absent, probe a,d with length three if d precedes a in ID order and four otherwise. Test whether d wins. This asks whether a→c or a→d exists. The only possible two-edge path from a to d then goes via c. If a→c exists it rules out a competing shortcut to e.
3. On a positive answer, test a→c to identify which of the two edges is present. On a negative answer, test a→e. Finish by testing b→e and c→e.

The proof establishes the upper bound and the separation from unrestricted shortcuts. A separate exhaustive Python search allowing different simultaneous queries found optimum five for IDs [2,3,0,1,4] in ancestry order, and four for [3,1,4,2,0]. These two finite minima are experimental. The three-parent control shows the failure when a has both a→e and a→c in addition to its mandatory edge.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryTwoParents.contrast
python3.13 -B research/lean/historytwoparents_controls.py
```

The fixture control adds one edge to an acquired DAG to obtain a five-site line, then simulates shortcut choices.
