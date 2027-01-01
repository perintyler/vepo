# When do agreement test costs add?

Consider two policies. The cost of their union is at most the sum of their individual costs. For finitely testable policies, take any two [minimum lists](HISTORYBASIS.md). Equality holds precisely when no word on either list supplies any word on the other. This includes supply by a different name or scale. It also includes one-way supply.

Literal disjointness does not suffice. A two-label 2 to 1 requirement supplies a two-label equal-count requirement. Their union takes one test. Conversely two families can share a redundant equal-count word and still have additive costs. For example, add this word to the family with ratio 2 to 1 and to the one with ratio 3 to 1. Their union needs two tests.

A policy can have infinitely many members yet admit a finite minimum list. In this history model a union admits a finite decision tree exactly when both policies do. A finite generating list for the union bounds the short representatives required by each component. See [finite testability](HISTORYFINITE.md).

## Exact accounting at a cap

Start with the [full-width reduction](HISTORYREFINE.md). Take the essential full-cap profiles in `Main`. Remove every narrower mixed original supplied by any of those profiles. Call the remaining family `Extra`.

The total budget is feasible exactly when it can pay for both components. No member of Extra can supply a full-width word because supply cannot increase width. Conversely Main supplies no word in Extra by construction. Each component can still have internal redundancy. Use the minimum cost of Extra.

At cap three take [0,1,2], [0,0,0,1] and [0,0,1]. The full-width word supplies the third word and misses the second. The cost is two. The control checks all three probe rows on generated graphs using acquired labels.

```lean
import AddIncrease
open Envelope.HistoryAdd
#check sizeIff
#check finiteJoin
#check residualCost
#check law
#check summed
#check noExtra
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdd.noExtra
python3.13 -B research/lean/historyadd_controls.py
```

Budgets count worst-case Boolean replies in the formal universal predicate model. No runtime or implementation claim follows.
