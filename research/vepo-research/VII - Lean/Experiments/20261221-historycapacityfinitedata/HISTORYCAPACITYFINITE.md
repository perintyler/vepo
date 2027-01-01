# Executable comparison and separating budgets

```lean
import BudgetCorpus
open Cache Cache.BudgetCompare Cache.Holding

def source : List (Arc Nat Nat Unit) := [⟨0,(.ok 0,true),0⟩]
def target : List (Arc Nat Nat Unit) := [⟨0,(.ok 1,true),0⟩]

#eval compareAll source [] target [] 1 (fun _ => 1) (fun _ => 2)
#eval (BudgetCompare.find source [] target [] 1 (fun _ => 1) (fun _ => 2)).map
  (fun c => [c.entries,c.bytes,c.weight 0,c.weight 1])
#check BudgetCompare.law
#check BudgetCompare.witness
#check BudgetCompare.binary
```

Expect false and some [1,1,1,2]. Neither graph has a designated empty start. One slot and one byte suffice for the required hit on key zero. The hit on key one is too expensive at that assignment.

Supply finite graphs and start lists, a natural minimum byte limit and well-ordered per-key intervals with lo ≤ hi everywhere. Use decidable equality for labels and keys. The comparison decides transfer from the first graph to the second under every admitted capacity. It builds one candidate for the lower weights and one for each distinct source label of a transition in the second graph. For the latter raise exactly the keys forced at that label. Repetitions may remain. Each candidate uses the tightest slot and byte limits of the first graph at those weights when that graph is valid.

A returned capacity is admitted, passes the first graph and fails the second. The search can stop at its first witness. There is no global ordering guarantee between separators with different weights. The candidate count does not measure total computation.

For finite trace inputs see HISTORYOBLIGATIONCOMPILE.md. Use `compareLabels ts f a b 1 (fun _ => 0) (fun _ => 1)` to decide transfer over **all natural capacities** for observation labels a and b on the same corpus and key map. HISTORYCAPACITYSHARED.md explains why binary tests suffice even with a positive byte floor of one. Coverage beyond the supplied traces remains a separate question.

```sh
python3.13 -B research/lean/library.py check Cache.BudgetCompare.binary
python3.13 -B research/lean/historycapacityfinite_controls.py
```

Controls compare Lean decisions with direct assignments and check returned weights. Ranked keys use disposable fixture data with synthetic policies.
