# How many fresh sites suffice?

```lean
import FreshLaw
open Envelope Envelope.HistoryFreshSolve
#check complete
#check law
#check least
#check impossible
#check collapse
#check universal
#check contrast
#eval minimum 3 1 1 [[0,1,2]] [[0,1,2]]
```

Use `check d k m n T S` for a specified fresh budget d and `minimum k m n T S` for the least one. Here k caps the exposed sites, m and n cap source and target parents, and T and S are respectively the source and target pattern lists. Only source tests have a fresh limit. Each list entry fixes the equality pattern and allows every injective naming. Scores resolve ties by smallest ID. Observations include both winner IDs or absence and the ordered survivor list. The domain comprises all bounded unit rows, with no single bound fixed across comparisons.

| Target allowance | Source allowance | Criterion |
| --- | --- | --- |
| At least two | Any | Fewer than two exposed slots or no target with two distinct sites |
| Zero or one | Zero | Ordinary transfer plus the reach trigger in HISTORYHORIZON.md |
| Zero | Positive | Original mixed words and reach in HISTORYOLDPAD.md |
| One | Positive | Projected mixed words in HISTORYUNARYSOLVE.md |

Positive limits include unrestricted source branching via `allSources`. Failure at one source parent gives a single counterexample for every source parent allowance at the same d. The proof gives existence. It leaves open whether the same pair works across different d. For arbitrary policies `complete` gives a propositional criterion.

Search ends at maximum source width. A result of `none` proves no finite d suffices. The distinct triple against itself at k = 3 has minimum one for target allowance zero and two for allowance one when m is positive. Allowance two makes every finite d fail.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFreshSolve.contrast
python3.13 -B research/lean/historyfreshsolve_controls.py
```

The rank controls use disposable Vepo labels. Their synthetic probes do not establish Rust equivalence.
