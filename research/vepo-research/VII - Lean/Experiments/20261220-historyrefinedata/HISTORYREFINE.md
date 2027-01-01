# Reducing history policies with unequal counts

A cap k limits the number of old IDs. A projected word comes from a raw word or from a selection of first occurrences, followed by any assignment of labels. Retain only images having between two and k distinct labels. See [the interface theorem](HISTORYINTERFACE.md).

For **any** policy, it suffices to test two groups together.

1. Collect the projected words with exactly k labels. If any has unequal counts, drop the equal-count members of this group. This is `Main`.
2. Keep original mixed words with fewer than k labels. These are the residual words. Some may be redundant.

Every minimal list for the projection represents each profile from the first group exactly once, whenever a finite minimal list exists. If every mixed original already has at least k labels, there is no second group. In that case a finite decision tree exists exactly when the first group has finitely many profiles. One test per profile gives the optimal worst-case number of Boolean replies under [the universal test semantics](HISTORYBASIS.md).

## Why a narrow image can be supplied

If the source face has enough labels, split a collision by giving one source label a fresh name everywhere it occurs. This preserves the ability to restore the exact old image. Repeat until the image has k labels. Splitting just one occurrence can violate the assignment rule.

If a face of a wide parent has too few labels, it must be a selection without repetitions. Its image then has fewer than k positions. A different full-width face supplies it by selecting that many first occurrences and mapping them to the desired labels.

## What can go wrong

At cap two the word [0,0,1,2,3] gives unequal ratios 1 to 4 and 2 to 3 from the raw word. Selecting first occurrences also gives 1 to 2 and 1 to 3. Neither pair supplies the other. The control uses four graph comparisons on acquired rank labels.

At cap three the policy containing [0,1,2] and [0,0,0,1] needs the narrow word too. The full-width word cannot produce a 3 to 1 split.

```lean
import RefineLaw
open Envelope.HistoryRefine
#check testLaw
#check mainRequired
#check possibleLaw
#check law
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryRefine.law
python3.13 -B research/lean/historyrefine_controls.py
```

The proofs are for bounded unit histories. The fixture checks generated graph comparisons separately. It provides no native oracle for universal implication.
