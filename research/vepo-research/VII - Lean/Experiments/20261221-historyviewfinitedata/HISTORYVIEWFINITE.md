# Decide directed validation given complete probe pools

```lean
import ViewFiniteExample
open Envelope Envelope.HistoryFiniteComparison Envelope.HistoryTripleSample
attribute [local instance] HistoryMenuCatalog.bitDec
#check HistoryFiniteComparison.valid
#check HistoryFiniteComparison.required
#check HistoryFiniteComparison.law
#check HistoryFiniteComparison.decision
#check HistoryFiniteComparison.noTransfer
#eval separates HistoryCapture.singleton probes
#eval validate false rows permitOne reveal [[]] HistoryCapture.singleton []
#eval validate false rows permitOne reveal [[]] HistoryCapture.singleton [[]]
#eval validate false rows permitOne reveal [[]] HistoryCapture.singleton probes
#eval validate false (HistoryBranchMask.cube 2) permitOne reveal [[]] HistoryCapture.singleton probes
```

Fix a sample of input patterns, a permitted hit predicate and an identification requirement shared by both readers. Use decidable replies. See HISTORYVIEWBASIS.md for completeness of each supplied pool. With complete pools, first run `separates` on each side. This tells whether any legal adaptive strategy can identify all inputs on that side. If either fails, this procedure gives no verdict about directed validation alone.

When both readers have an identifying strategy, `validate` is exact with complete pools. Even with just legal pools a rejection rules out universal validation. An acceptance then covers only the tested keys unless another argument supplies sufficiency.

For each center and each selection from its pool, a key groups the center's class and distinguishes every other input. Discard keys violating required identification. Test every resulting directed pair. The single-pair check decides scan correctness across arbitrary budgets by permitted sample coverage and two conditional agreement tests, including the exception for a constant destination on permitted inputs. This property concerns transfer of policy feasibility. See HISTORYVIEWSTATIC.md for why adaptive comparisons reduce to these partitions.

In the example only 1 is permitted and [1,3] is sampled. With no target questions the scan validation test passes. With the empty word as one question it fails. The complete target pool also fails and sampling the entire cube repairs it. The executable enumeration may repeat partitions and grows exponentially in the number of probes.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFiniteComparison.noTransfer
python3.13 -B research/lean/historyviewfinite_controls.py
```
