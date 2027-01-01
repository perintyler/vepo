# Least set of alternatives for a fixed target

```lean
import BranchLocalExact
open Envelope Envelope.HistoryBranchLocal
#eval panel (fun i : Fin 2 => i.val == 0) (fun i : Fin 2 => i.val == 1)
#check HistoryBranchLocal.jointChannel
#check HistoryBranchLocal.rawChannel
#check HistoryBranchLocal.sufficient
#check HistoryBranchLocal.fiber
#check HistoryBranchLocal.exact
```

Work on the fixed graph family of HISTORYBRANCHJOINT.md. For one target, which other patterns must a test corpus contain so that successful recognition on the corpus implies full recognition **for every legal menu**?

For both raw and joint answers include every one-bit change and every incomparable pattern. Incomparable means both adding and deleting missing shortcuts. All these comparisons are necessary and together they suffice. The set can be smaller for a particular menu.

For sufficiency, each reply has a constant value between any two comparable patterns with equal replies. This applies to each word in a list. If a distinct comparable alternative agrees with the target, so does a one-bit change toward that alternative. For incomparable alternatives, compare directly.

To show necessity, omit one required alternative. For every pair of coordinates, including repeated pairs, check whether the target and the omitted pattern have the same number of missing shortcuts on that pair. If so, include two probes, one with a single tip and one with two tips. These distinguish counts 0, 1 and 2. Equal coordinates are fixed by the repeated pairs. Across the two sides of a swap every pair must have opposite bits. This leaves exactly two possible patterns agreeing with the target. In the one-bit case only the changed coordinate remains free.

The argument applies to channels whose equality is preserved by joint equality and implies raw equality, provided they also have the interval property. The converse construction concerns the target's own equivalence class. Other answers may also be shared. HISTORYBRANCHMASK.md addresses that distinction.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchLocal.exact
python3.13 -B research/lean/historybranchlocal_controls.py
```
