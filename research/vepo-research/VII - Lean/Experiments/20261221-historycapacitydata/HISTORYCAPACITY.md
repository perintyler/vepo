# Which changes preserve every cache budget?

```lean
import BudgetLabel
open Cache Cache.BudgetOrder
#check BudgetOrder.binary
#check BudgetOrder.law
#check BudgetOrder.iffBudget
#check BudgetOrder.criterion
#check BudgetOrder.refinement
#check BudgetOrder.previewOrder
```

Use the forced holdings of HISTORYOBLIGATIONS.md. Compare systems R and T over the same key type. Ask whether every slot bound, byte limit and natural weight assignment that works for R also works for T. Policies may change.

If R never works, the implication is vacuous. Otherwise two conditions are necessary and sufficient.

1. T has no required hit on an error and no initial label with a forced key.
2. Each nonempty forced set of T is contained in the forced set at **one** state of R. Different target states may use different witnesses.

Use this condition in both directions to test equivalence. Equal maximum slot counts alone do not suffice. Compare {a}, {b}, {a,c} with {a,b}, {a,c}. Both peak at two slots. Give a and b weight one, c weight zero and set a one-byte limit. Only the first family fits.

Zero and one weights suffice to test all budgets when a zero-byte limit is allowed. Use free keys to transfer a finite slot bound. For a missing nonempty target set W, charge exactly its keys one byte each and allow |W|−1 bytes at that bound. This separates the systems. The proof allows arbitrary graphs and uses classical choice. The class of tests need not be finite. The controls include a positive-byte-only counterexample to the binary shortcut.

For traces, a projection from finer observations to coarser ones on all admitted cuts allows a coarse policy to run on the finer labels. Longer preview recovers shorter preview by truncation. This is a sufficient condition. Use the forced-set criterion for an exact test.

```sh
python3.13 -B research/lean/library.py check Cache.BudgetOrder.criterion
python3.13 -B research/lean/historycapacity_controls.py
```

No assertion about the costs or behavior of Vepo's own cache. The ranked fixture supplies parents and IDs, and the traces and budgets are modeled.
