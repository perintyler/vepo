# What fits in one fresh vertex?

```lean
import AliasLaw
open Envelope Envelope.HistoryAliases
#check roots
#check score
#check raw
#check sufficient
#check one
#eval HistoryMutual.candidate 0 [0,1,2,2] [0,1]
#eval HistoryMutual.candidate 1 [0,1,2,2] [0,1]
```

Both examples have the same proportions after the first two source labels are mapped to the same old site. Only the second has room for that mapping. The two evaluations return false and true.

For budgets zero and one the condition in HISTORYMUTUAL.md is necessary and sufficient for transfer on bounded unit rows under unary extensions. This holds for arbitrary policies. Check every mixed target projection fitting the exposed cap, including projections of subsets of the deduplicated word. A successful source must fit and must have a nonempty raw projection proportional to that target. A mixed profile needs at least two entries, so the short representative alternative adds nothing at these budgets.

## A construction for any budget

Choose one source label in each fiber of a proportional assignment and give it the assigned old ID. Each remaining distinct source label gets a new child of its assigned old site. Distinct input labels now have distinct IDs. The number of children is at most the budget by the width test.

Every feasible old score increases by the total number of occurrences of fresh children. A repeated child contributes each time. At least one old input is present, so no fresh candidate is feasible. Thus the same old winner survives including ties by ID, and infeasibility is preserved.

The raw construction works at any budget. The more general implication in `sufficient` takes a separate premise `Filtered` for the short representative case.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAliases.one
python3.13 -B research/lean/historyaliases_controls.py
```

The disposable graph provides ordered IDs and edges. The fresh children and deletion are synthetic.
