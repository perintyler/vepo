# A single hidden edge defeats every fixed fresh budget

```lean
import DeepPrint
open Envelope Envelope.HistoryDeepGraph
#eval emit 3 true
#eval emit 3 false
#check witness 2
#check cuts
#check graphs
```

For fresh budget d use `emit (d+1) true` and `emit (d+1) false`. The printed edges run from child to parent. Only 0 and 1 are exposed. Both private paths lead to 2. Removing the hidden shortcut from 3 times (d + 1) to 2 adds one step on the left. The old pair's winning ID remains 2 and its optimum score goes from 2d + 4 to 2d + 5.

## What the proof covers

* Both graphs are acyclic in the same finite box with exclusive bound 3d + 7.
* Their only difference is one deleted edge with both ends hidden.
* For any source pattern and any parent allowance, all source tests with at most d fresh vertices agree.
* Every mixed target pattern admits a distinguishing continuation with parent allowance two and unrestricted fresh count.

Thus when the target parent allowance is at least two, the transfer test on all finite DAGs or just single hidden deletions succeeds exactly when the old cap is below two or the target policy has no mixed pattern. Arbitrary source policies are allowed. The counterexample changes with d.

A private intermediate can be reached from only one exposed site. For a mixed old word the sink is the only common reachable candidate, and the graph realizes the exact branch minima. The old optimum theorem lifts this equivalence through every compatible extension. This connects the [abstract fork](HISTORYDEEP.md) to the printed DAGs.

## Replay

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryDeepGraph.witness
python3.13 -B research/lean/historydeepdag_controls.py
```

The independent controls use breadth-first distances on the printed graphs, testing bounded agreement and a longer two-parent continuation. Rank labels are acquired separately in a disposable fixture. The theorem concerns graph histories in Lean. It makes no assertion that a particular Vepo command implements this observation.
