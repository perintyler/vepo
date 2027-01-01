# Counting symbols across an entire target transcript

```lean
import BranchSymbolLaw
open Envelope Envelope.HistoryBranchSymbols
#eval (selected (fun i : Fin 4 => i.val != 2) [2,2,4,5,7,7]).map Fin.val
#check HistoryBranchSymbols.expense
#check HistoryBranchSymbols.paid
#check HistoryBranchSymbols.lower
#check HistoryBranchSymbols.traceLower
```

Take a fixed target with k missing shortcuts. A list of joint questions that distinguishes the target from all n single-bit changes uses **at least n + k + [k < n] symbols**. Brackets contribute one if the condition holds and zero otherwise. The list need only work against these neighbors. The same bound applies on the accepting trace of a deterministic tree recognizing the target against all patterns, including when it sees a function of the joint reply. Other input traces may be shorter.

Each coordinate change requires that leaf somewhere in the list. Additionally each missing coordinate needs a distinct tip occurrence. If there is any present coordinate, one more tip must cover the change to missing. A word can cover several changes. To see why it still pays for them, count its distinct selected missing coordinates, say r.

- For a deletion detected by the raw test, after deletion the losses must be below the tip count. At least r−1 missing coordinates remain. A reduced detection requires r = 1.
- For an addition detected by the raw test, original losses are already below the tip count and at least r. A reduced detection requires r = 0.

In either case a detected change needs the tip. The obligations for a word never exceed its count of tips. Summing gives the result.

The neighbor hypothesis suffices for the cost bound alone. With two leaves, [2,3,5,5] gives identical joint replies for the two singleton missing sets. Either singleton is separated from both its single-bit neighbors. See HISTORYBRANCHTRADE.md for exact recognition budgets.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchSymbols.traceLower
python3.13 -B research/lean/historybranchsymbols_controls.py
```
