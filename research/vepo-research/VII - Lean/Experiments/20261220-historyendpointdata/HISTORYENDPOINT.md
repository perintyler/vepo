# When the old winner is one of the inputs

```lean
import EndpointLaw
open Envelope Envelope.HistoryEndpoint
#check law
#check two
#check enough
#eval HistoryEndpoint.minimum 2 1 1
#eval HistoryEndpoint.minimum 3 1 1
```

Orient distinct old sites so the known winner is y. Its price is the distance from x to y and ranges from 1 to C. For deterministic paired comparisons with one common chain length per attempt and separately flagged omissions as in HISTORYLOSSES.md, the exact worst-case attempt count is

* zero for C ≤ 1
* 1 + max(e,d) for C = 2
* ⌈log₂ C⌉ + e + d for C ≥ 3.

With just two possible prices, ask the same separating question and retain the last successful answer from each side. This works even if no attempt yields a complete pair. With at least three prices, the middle price and its two neighbors force the two loss budgets to add. Binary search with retries meets this lower bound.

The theorem covers all bounded unit rows satisfying the known winner and reply hypotheses. The test returns an equality decision. It does not acquire the initial winner. Controls compare the minimum with finite exhaustive search, exercise both ID orders and use a ranked graph with simulated subdivision and omissions.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryEndpoint.law
python3.13 -B research/lean/historyendpoint_controls.py
```
