# Which shortcuts survive reduction?

```lean
import BranchHiddenLaw
open Envelope Envelope.HistoryBranchHidden
#check HistoryBranchHidden.cleared
#check HistoryBranchHidden.detects
#check HistoryBranchHidden.mask
#check HistoryBranchHidden.fails
#check HistoryBranchHidden.law
```

Start with the single-vertex case of HISTORYBRANCHBIAS.md. If Favors fails, all observations agree. Otherwise let J be the nonempty set of leaves that are parents of the fresh site f. Agreement on every reduced winner is equivalent to agreement on the shortcut bits outside J.

- Without f in the query, the old winners agree.
- With f, reduction removes its parents. Direct access from f to the root fixes that distance. No remaining site needs a removed leaf's shortcut.
- For i outside J, [i,f] survives reduction and picks the root precisely when leaf i has a shortcut.

For positive n no single fresh vertex can identify the whole family from reduced winners, even with unlimited parents. The exact threshold for one fixed legal common extension is two fresh sites and a parent budget of two per site. HISTORYBRANCHREDUCED.md provides the construction. With no leaves the empty extension suffices.

The quantifier matters. CanRead requires one extension for all histories and all coordinate questions. A bounded control also varies the parent list per coordinate. For n at least two, choosing a different leaf as the parent allows a one-site test of an individual target.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchHidden.law
python3.13 -B research/lean/historybranchhidden_controls.py
```
