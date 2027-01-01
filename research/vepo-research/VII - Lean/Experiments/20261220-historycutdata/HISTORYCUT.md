# Single hidden edge deletions suffice for the full parent table

Fix any source and target policies, an upper bound k on exposed old IDs and independent parent bounds m and n on fresh vertices. The following universal implications are equivalent.

1. On every bounded pair of unit rows, agreement on the source under m implies agreement on the target under n.
2. The same holds on every finite DAG pair.
3. The same holds on every finite DAG pair differing by deletion of one edge with both endpoints hidden.

The DAGs share the exposed interface. Paths run toward parents. Deletion may change reach between exposed IDs. The equivalence concerns the universal tests. It does not turn a specific failing pair into a deletion inside that pair.

## Four ways to refute transfer

* An inactive source can miss a reach change. Expose 0 and 1 on the chain 0 → 2 → 3 → 1. Delete 2 → 3. Even an oversized mixed target can name two exposed IDs and pad the rest with isolated names.
* Add 2 → 4 → 3 to both chains. The same deletion now preserves exposed reach and every unary observation, but the best cost for [0,1] changes from three to four. Every mixed target can expose this with binary continuations. In a small example, use fresh tips 9 and 10 with exits to 0 and 1 respectively. Give 9 a second exit to 5 and 10 a second route 10 → 8 → 7 → 6 → 5. Candidate 5 costs five throughout. Candidate 1 wins the tie at five before deletion and loses at six afterward.
* For ordinary profile gaps use the [incomparable DAGs](HISTORYDAG.md).
* For direct profile gaps use the [comparable DAGs](HISTORYBRIDGE.md).

## Compute the least exposed size

For finite lists, use the [budget procedure](HISTORYBUDGET.md). A returned threshold is the minimum number of exposed sites of any counterexample, attained by a single hidden deletion. This does not minimize total vertices. The existence proof in `sharp` is classical. The local `emit` prints the two chain families.

```lean
import DeletionFailure
open Envelope Envelope.HistoryDeletion
#eval emit true true
#eval emit true false
#eval HistoryBudget.cutoff 1 2 [[0,1]] [[0,1]]
#check cuts
#check graphs
#check law
#check decideCuts
#check sharp
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryDeletion.sharp
python3.13 -B research/lean/historycut_controls.py
```

The acquisition control uses ranks from a disposable Vepo history. Edge deletions, detours and continuations are mathematical experiments. They give no guarantee that a specific ordered graph can be produced by repository operations.
