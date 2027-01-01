# Find the first exposed interface size that invalidates transfer

For a list T of source patterns, a list S of target patterns and natural parent allowances m and n, use `cutoff m n T S`. The answer concerns **all bounded unit row pairs**, ordered by the number of exposed old IDs allowed. A returned `some x` means transfer holds exactly at caps below x. A returned `none` means transfer holds at every cap. For one cap use `check k m n T S`. These tests do not read a repository.

```lean
import RegimeOrder
open Envelope Envelope.HistoryBudget
#eval cutoff 0 0 [[0,1]] [[0,1,2]]  -- some 3
#eval cutoff 1 1 [[0,1]] [[0,1,2]]  -- some 2
#eval cutoff 0 0 [[0,0,1]] [[0,1]]  -- some 2
#eval cutoff 1 1 [[0,0,1]] [[0,1]]  -- none
#check law
#check threshold
#check allCaps
#check monotone
#check diagonal
```

The [classification](HISTORYDIRECT.md) selects the algorithm. For zero source allowance the direct test compares whole mixed words by asking for ordinary supply in both directions. With both allowances zero, check the original targets and separately require reach if any target is mixed. With target allowance one, check every mixed image including filtered projections. Finite names suffice since an image can be renamed to its first-occurrence indices without altering its width or direct supply. Computing the full list may be expensive.

For example, projecting a three-symbol target to two old IDs requires both equal counts and a two-to-one split. The split can cover equal counts through ordered reduction under ordinary matching. Discarding that obligation would wrongly accept a parentless source containing only the split.

Increasing m preserves success. Decreasing n or k preserves success. Changing m and n together from zero to one can change success either way, as the examples show at k equal to two. All equal positive allowances give the same universal implication.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBudget.pruning
python3.13 -B research/lean/historybudget_controls.py
```

The audit includes RegimeOrder and its dependencies. The disposable fixture supplies ranks. All parent-bound comparisons are modeled, including the first failures. No native or DAG completeness is asserted.
