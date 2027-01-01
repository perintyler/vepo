# History equivalence with two query limits

`Envelope.HistoryCaps.law` takes d distinct IDs and m total positions, both at least two. Assume visible IDs and every old destination lie below B, and only visible IDs have rows. Two histories are interchangeable in every common legal extension exactly when both conditions hold.

* Each visible pair agrees on reachability, including the diagonal.
* For every visible word of length 2 through m using at most d IDs, the best pair (total length, ID) agrees. Absence must agree too.

The observer sees the ordered maximal list and the winning ID, if any, on the raw and maximal words. It never reads the total. Extensions may be arbitrarily large. Old rows are relations on attainable lengths. They need no diagonal, acyclicity or triangle inequality. Upon entering an old row the continuation uses its stated costs. Giving a free stop there can change the result for non-unit rows.

## Why both counts survive

`BudgetEntry` chooses one cheapest way into the old history per input ID and candidate. Use it at every occurrence. Splitting occurrences independently can violate d. Reduction only discards positions. This proves sufficiency even without a numerical ID bound.

For reachability put a fresh child of x against y and look for y in the maximal list. For a mixed word, use one fresh tip per label. Give each tip the old label as parent and another parent on a chain to a common late root B. The first label uses one chain and every other label uses the other. Attach at depth equal to the old contribution to a proposed winner. Each tip adds one to the old cost and one to the root comparison. Only B competes from the fresh region. Ties favor old IDs. Testing each history at its own winning total recovers equality. For a constant word, split the first occurrence from the rest into two tips, preserving length.

```lean
import BudgetLaw
open Envelope Envelope.HistoryCaps
#check law
#eval [1,2,1,2].map (tip 4 4)
#eval (rails (fun x => x<4) 4 4 1 (fun _ => 1)).parents (tip 4 4 1)
```

On edges 1→0 and 2→0 the four positions tie at eight and 0 wins. Subdividing 2→0 through 3 raises the old total to ten. The root wins at eight. Putting both tips on one branch masks the difference.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCaps.law
python3.13 -B research/lean/historycaps_controls.py
```

The finite test panel is tailored to the input family. The scripts read Lean parents and score by breadth-first search. The disposable Vepo check acquires the old parents and lexical ranks. It models the new probes and graph edits.
