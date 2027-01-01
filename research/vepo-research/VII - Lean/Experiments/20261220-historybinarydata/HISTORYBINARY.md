# Two exposed IDs suffice to decide whether finite testing is possible

Let P be any target policy, possibly infinite. An unknown policy Q can be any set of words. The decision is whether Q agreement implies P agreement over [every bounded unit history pair with at most k exposed IDs](HISTORYINTERFACE.md). Each query is a Boolean predicate tested universally on Q.

For every k ≥ 2, a finite decision tree exists exactly when a finite tree exists for the unrestricted problem. The decisions themselves can differ. At k = 0 or 1 every instance is true.

## The arithmetic test

Only mixed words matter. Let L be a word's length and c the count of a label. A positive integer D works as the length of a proportional representative exactly when L divides D times c for every label. Use D times c divided by L copies of that label. Testability is equivalent to the existence of **one positive D for all mixed words of P**.

For each mixed word, put one label on one side and all others on the other side. If all such binary splits have representatives of lengths between 1 and B, take D to be the least common multiple of 1 through B. Each split establishes the divisibility condition for its isolated label. This proves sufficiency for unrestricted testability. Conversely a uniform representative bound for P also bounds all its projected faces by the [width criterion](HISTORYWIDTH.md).

## Which tests are needed?

Any successful tree yields a finite plan of printed comparisons whose interfaces all fit the original cap. Its size is bounded by the number of queries on the tree's positive path for the projected target policy. The plan exists even for arbitrary predicates. Oracle replies and selection of the list can require classical reasoning.

The finite controls illustrate two distinctions. Counts 3,5,22 require total length 30, while all projections onto two symbols fit within 15. A single unrestricted pattern with four distinct labels yields two essential binary comparisons, at ratios 1 to 2 and 1 to 3. A balanced pair follows from either. Finite testability alone says nothing about equality of optimal costs.

```lean
import BinaryCapLaw
open Envelope.HistoryBinary
#check law
#check price
#eval common 5
#eval represent [4,9,4,4,9,4] 3
```

Expect 60 and [4,4,9]. The constructor uses integer division. Check divisibility before using its result.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBinary.law
python3.13 -B research/lean/historybinary_controls.py
```

The Vepo control acquires concrete IDs and parent edges. Printed comparisons on those coordinates are modeled observations.
