# A single hidden edge tests universal coverage

The [proportional coverage test](HISTORYCOVER.md) remains necessary and sufficient for **all finite DAGs**. It even characterizes implication on pairs differing by one hidden edge, with no reach between distinct visible IDs. See `Envelope.CoverDAG.dagLaw` and `law`.

For a particular missing mixed word w, `emit w a true` and `emit w a false` print such a pair, with a chosen from w. According to `result`, a policy gives equal observations in every common legal separated extension exactly when none of its mixed faces has a relabeling proportional to w. Each face can merge symbols for this test.

## Inspect a 3-to-1 gap

```lean
import GatePrint
open Envelope Envelope.CoverDAG Envelope.HistoryCover
#check result
#eval (source [0,0,0,1] 0,center [0,0,0,1])
#eval emit [0,0,0,1] 0 true
#eval emit [0,0,0,1] 0 false
```

The second list loses edge 28 → 2. Both endpoints are hidden from visible inputs 0 and 1. At the target, candidate 2 wins at 20 in the first graph. A later rival wins at the same cost in the second. Words with counts 1 to 1 and 2 to 1 miss the change. Three separately named classes with counts 2, 1, 1 can reveal it using two entries at the same old label.

## Construction and scope

Let L be the length of w. The visible IDs are its symbols. Set B to 3 times their sum with repetitions plus 4. Each visible x has its own chain with slots x+Bj at depths 0 through 2L+1. Every positive table distance d becomes an exit edge from depth d−1 to its terminal. The two graphs differ only in the chosen exit to the center. All vertex ranks lie below B(2L+2), including unused room in this bound.

The proof uses exact pure optima and visible reach to compare the graph realizations. A fresh label allowed beside the smaller table may already be a chain slot in its graph. Reusing such an extension unchanged would violate separation. The theorem is about abstract ordered IDs, with unrestricted extension size. Neither deletion on a live store nor a claim about constructing chosen ID preimages follows.

```sh
python3.13 -B research/lean/library.py check Envelope.CoverDAG.result
python3.13 -B research/lean/historydag_controls.py
```

The fixture reads parent edges and rank order. The removed edge and the emitted pair are modeled separately.
