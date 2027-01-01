# One implication test per target pattern

For a policy Q and a **mixed** target word w, the following statements are equivalent.

* On every bounded pair of old histories, agreement under Q implies agreement on w.
* Some single pattern u in Q has that same universal implication.
* Some mixed [face](HISTORYCOVER.md) of u can be relabeled with exactly the multiplicity proportions of w.
* Q distinguishes the [two printed DAGs](HISTORYDAG.md) for w and a chosen symbol in w.

Any choice of deleted exit owner works. The last test asks whether Q distinguishes the pair under some common continuation. Merely looking at old ID winners does not in general decide agreement.

## A shorter coverage check

Check each raw mixed target once. A proportional map onto its symbols lets you select a single source representative of each requested survivor. Filter the source's first occurrences to those representatives. The output may arrive in a different order, but it has the same counts. Selecting the whole inverse image could introduce unequal weights.

Keep source filters. For example [0,1,2] covers [0,1] through a two-element subset. A direct relabeling of three positions cannot split evenly. This simplification addresses universal implication. Testing equivalence of one fixed pair of histories still requires the [survivor conditions](HISTORYSHAPE.md).

For arbitrary policies choose a source separately for each target. For arbitrary rows also check that Q enables a comparison if the target policy does. With unit rows or bounded DAGs, only mixed targets matter.

## How restricted families differ

| Graph pair generated for | [0,0,1] detects | [0,0,0,1] detects | [0,0,1,2] detects |
|---|---|---|---|
| [0,0,1] | yes | no | yes |
| [0,0,0,1] | no | yes | yes |
| [0,0,1,2] | no | no | yes |

Restrict to the first two pairs. The first two tests together cover the third test's distinctions on this family. Neither alone does. The last row disproves the universal implication. Lean proves this case in `cooperation`. A separate finite check combines two disjoint examples into three histories on four ranks from a disposable Vepo fixture. Only the original ranks and parents are acquired. The combined histories are modeled.

```lean
import AtomLaw
open Envelope Envelope.HistoryAtom
#check single
#check family
#check cooperation
#check law
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAtom.law
python3.13 -B research/lean/historyatomic_controls.py
```
