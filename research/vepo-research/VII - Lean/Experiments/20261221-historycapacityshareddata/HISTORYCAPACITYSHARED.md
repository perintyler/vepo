# Weight tests for two observations of the same traces

```lean
import BudgetPairLaw
open Cache Cache.BudgetOrder
#check BudgetOrder.shared
#check BudgetOrder.sameCorpus
#check BudgetOrder.examples
#check BudgetOrder.ceiling
#eval Compile.preview sample id 0 splitCost
#eval Compile.preview sample id 1 splitCost
```

Compare the same trace language and key map under two observation functions. Each function assigns a label at each split of a trace. Ask whether every capacity feasible under the first is also feasible under the second. Allow arbitrary slot limits, byte limits at least m and weights from zero to b in the test family.

**The sharp universal condition is 2b > m.** Every forced key comes from some required hit. Each required hit occurs under both observation functions, possibly at different labels. Thus a singleton always has a witness. Every larger simultaneous demand is covered by the large-set test in HISTORYCAPACITYPOSITIVE.md when 2b > m. For arbitrary graphs the same sufficiency proof needs only one-way coverage of individual forced keys.

## A sharp example

Use these three traces. A star requires a hit. Otherwise a key can be acquired with bypass.

    A B A*
    A B B*
    A C A* C*

The two labels in BudgetPair inspect prefix length and distinguish the C branch. At the shared A B prefix the finer label reads whether the next key is B. The coarser label forgets this. Both require two slots because of the last trace. Only the coarser label must retain A and B together. If 2b ≤ m, every pair fits the byte limit. To distinguish the labels, give A and B unit cost, C zero cost and allow one byte and two slots.

The universal lower bound uses these particular labels on Nat keys with Unit errors and identity encoding. The two executable preview calls also return false and true on this example. They test ordinary prefix and one-event preview separately.

```sh
python3.13 -B research/lean/library.py check Cache.BudgetOrder.ceiling
python3.13 -B research/lean/historycapacityshared_controls.py
```

The ranked control uses ID and parent data with modeled requests. No claim that production Vepo supplies these labels.
