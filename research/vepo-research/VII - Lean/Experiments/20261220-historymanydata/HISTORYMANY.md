# Does source branching help a unary target?

```lean
import ManyReject
open Envelope Envelope.HistoryMany
#check law
#check collapse
#check uniform
#check universal
#check reject
#check least
#check pair
```

For a fixed fresh budget and exposed cap on bounded unit rows, every positive source parent limit gives the same universal implication for unary targets. This includes dropping the parent limit entirely while retaining legality, separation, injective naming and the fresh budget.

The test and least budget in HISTORYUNARYSOLVE.md therefore apply unchanged. In particular, two fresh vertices remain necessary and sufficient for [0,0,1] to certify [0,1] at exposed cap at least two. The results do not equate zero parents with one parent or assert that every specific pair of histories is insensitive to branching.

## A single pair can defeat every source allowance

If unary transfer fails, some bounded unit rows agree on all source tests even with unrestricted parent lists and fail a unary target test. For finite pattern lists the projection returned by `HistoryUnarySolve.miss` determines such a pair.

The proof uses mutually reachable rows from HISTORYMUTUAL.md. For any given candidate, a single entry choice per repeated input suffices. That choice may depend on the candidate. The score comparison handles the entry offsets and fresh candidates separately. A winner on a filtered list longer than the fresh budget would require an old survivor. Any other survivor then reaches that old site through an old entry, contradicting survival. This argument uses no bound on parents.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryMany.universal
python3.13 -B research/lean/historymany_controls.py
```

Direct comparisons enumerate small branching schedules on the abstract rows. The fixture supplies ranks for separate examples.
