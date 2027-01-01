# Compute the sample from a finite question list

```lean
import ViewTripleWeak
open Envelope Envelope.HistoryTripleSample
#check HistoryTripleSample.agreement
#check HistoryTripleSample.criterion
#check HistoryTripleSample.direction
#check HistoryTripleSample.optimal
#check HistoryTripleSample.counter
#eval HistoryTripleSample.packed false 6
#eval HistoryTripleSample.packed true 6
```

For each distinct pair scan every other pattern on the full cube. Each outsider needs one listed question separating it while preserving the pair. With legal questions a successful test certifies the pair can form a two-element class. Exactness on all pairs is equivalent to Captures, which requires such witnesses only for pairs that can form a two-element class. Basis, preserving all realizable splits of triples, suffices.

Under coordinate reads and Captures, choose gives the least sample by membership for the requested identity comparison. For a directed change, jointList takes the union of the forward source and reverse target requirements. Both lists of probes must satisfy their respective coverage conditions. Row-count optimality does not optimize the probe lists.

In the synthetic two-bit example, masks 1 and 2 can be hits. Enabling an extra exclusive-or question allows the zero and all-ones inputs to form a class. The identifying forward sample grows from [1,2] to [0,1,2,3].

Having an injective strategy alone is insufficient. Suppose every source query reveals the whole pattern. The source tree either stops immediately or identifies everything. With only 1 permitted, sample [1,3] passes forward validation against identity and reverse validation for joint replies. Yet changing from the stopping source to the joint query separating zero from all nonzero patterns fails on this sample. This example uses unrestricted trees. The extra questions and reveal interface are synthetic.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryTripleSample.counter
python3.13 -B research/lean/historyviewtriple_controls.py
```
