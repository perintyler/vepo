# Deciding unary transfer for finite lists

```lean
import UnaryCompact
open Envelope.HistoryUnarySolve
#eval check 1 3 three three
#eval compact 1 3 three three
#eval miss 0 3 three three
#eval miss 1 3 three three
#eval minimum 3 three three
#eval minimum 3 [[0,0,1]] three
#check law
#check compactLaw
#check reject
#check strongest
#check least
#check impossible
```

The two checks return false. The misses are [0,0,1] and [0,1]. The minima are some 2 and none.

* `check d k T S` tests transfer from source list T to target list S at exposed cap k and fresh source budget d. Both parent limits are one. The model is bounded unit rows. The target has unrestricted fresh count.
* `miss d k T S` returns a failing mixed target projection, if one exists. The theorem `reject` assigns two explicit bounded rows on its members. Every source passes, and a target fails.
* `minimum k T S` returns the least sufficient fresh count. None means no finite budget suffices. It is enough to scan through the maximum source width.
* `compact` keeps a representative for each distinct normalized count profile up to relabeling. It makes the same decision. Generating the projections and comparing profiles can still be expensive.

## Why the earlier pruning fails

The single pattern [0,1,2] ordinarily implies itself. At cap three the old pruned target list keeps a permutation of that triple. Its raw projection supplies itself using no fresh vertices. But the balanced pair also needs to be tested. With one fresh vertex the triple fits on two old sites. Its three occurrences cannot be divided evenly between them. Two fresh vertices suffice by filtering.

For mixed projections v and w, supplying v implies supplying w uniformly over all source patterns and budgets exactly when their profiles agree. Necessity follows by using v itself as the source with zero budget. This quantifies over all budgets including zero. It does not claim optimal pruning at any single positive budget.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryUnarySolve.compactLaw
python3.13 -B research/lean/historyunarysolve_controls.py
```

The fixture uses ranked IDs to check the three-site calculation. The rejecting rows allow cycles and need not be native DAG histories.
