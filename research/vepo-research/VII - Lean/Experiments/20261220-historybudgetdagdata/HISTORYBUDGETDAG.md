# Which policies admit a finite fresh budget?

```lean
import BudgetGraphLeast
open Envelope Envelope.HistoryBudgetGraph
#eval cutoff 2 2 [[0,1]] [[0,1]]
#eval cutoff 1 1 [[0,1]] [[0,1]]
#eval minimum 3 0 [[1,2,3,4],[1,2,3]] [[1,2,3]]
#eval minimum 3 0 [[1,2]] [[1,2,3]]
#check rows
#check graphs
#check cuts
#check increase
#check allCaps
```

There are two different optional results.

* `cutoff m n T S` is the first exposed cap at which no finite fresh source budget suffices. The examples return some 2 and none. Here none means every old cap succeeds. A single choice of fresh budget then works at all caps.
* `minimum k n T S` is the least successful fresh source budget at old cap k when the source allows zero parents. The examples return some 1 and none. Here none means every fresh budget fails.

Source and target parent allowances are m and n. The target fresh count is unrestricted. T and S are finite pattern lists. The results apply on bounded unit rows, finite DAGs and pairs differing by one hidden deletion.

## Arbitrary policies

Existence of some finite budget agrees across all three domains. At target allowance zero or one, the exact criterion is that some source width bound suffices for ordinary transfer. If a deletion test succeeds at budget d then ordinary transfer needs only the source patterns of width at most d + k. Larger patterns have no injective naming available. The [width upper bound](HISTORYHORIZON.md) gives row transfer at d + k. Agreement on additional source patterns still implies agreement on that truncated policy. At target allowance two or above the [hidden fork](HISTORYDEEPDAG.md) gives the complete criterion.

Existence does not imply equality of least budgets. The general converse above can add k vertices. At source allowance zero, the equivalence holds at each fixed budget.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBudgetGraph.allCaps
python3.13 -B research/lean/historybudgetdag_controls.py
```

The fixture supplies a graph and ranked IDs. The control compares that graph to a synthetic deletion.
