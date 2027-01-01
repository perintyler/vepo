# How far and how often to test a fork model

[Recognizing a fork](FORKCLASS.md) gives a shortest distinguishing word on a given graph. Here are the guarantees available before you inspect all its distances.

Use distinct visible IDs in one fixed order. Query words may repeat IDs. Compare both winner and total cost, including absence. All edges have unit cost and the empty walk at an ID has cost zero. There must be at least two visible IDs. In the common-parent model every visible ID points to the same hidden i.

## Length sufficient for full agreement

Count h hidden IDs, including i, with h ≥ 1. A list containing every invisible edge destination suffices. The worst-case limits are sharp.

| Candidate graph | General order | Every visible ID below i |
|---|---:|---:|
| Arbitrary directed graph | h + 2 | h + 1 |
| DAG | h + 1 | max(2, h) |

If every query through the stated length agrees, every visible word agrees. The history theorem then gives substitution under legal extensions. For the edgeless model, length two always suffices.

A shortest walk between different visible IDs has a simple interior containing only hidden vertices. So h hidden vertices allow at most h+1 steps. One extra copy of the destination can turn a losing ID tie into a strict win. In a DAG, after all direct-parent conditions pass, i cannot occur on that walk. The same saving applies if i cannot reach a visible vertex, even with other cycles. The stronger `horizon` theorem only needs a list covering hidden vertices on walks between distinct visible ports.

The extremal family has n+1 hidden IDs, namely i and n fresh IDs starting at T. Add a chain from x through the n new vertices to y. With the loop flag set, start the chain at i. This adds one step from x and creates a cycle through y. The first failing length is exactly max(2, n+1 + loop + [i < y]), where flags contribute zero or one.

## Least number of fixed tests through a given length

With N distinct visible ports and a word limit k ≥ 2, the exact budget against all finite DAGs is

| Model | Limit | Number of words |
|---|---|---:|
| Empty | Any | N(N−1)/2 |
| Common parent | 2 | N(N−1)/2 |
| Common parent | 3 or more | N(N−1) |

Use `panel 2 ids` for the first two cases and `panel k ids` for the last. Every test has length at most k. The panel at k > 2 includes x once followed by k−1 copies of y for each ordered pair. The upper bound works on cyclic graphs too. Every such multiset can be the only disagreement through k, witnessed by adding a private path from x to y. A larger graph may be needed as k grows. This minimum assumes no separate bound on hidden vertices. The cutoff B restricts visible IDs and model labels. Candidate graphs may use higher IDs.

```lean
import ForkBudget
open Envelope.ForkHorizon
#eval panel 2 [0,2,4]
#eval panel 4 [0,2,4]
#eval cost 4 3
#eval Envelope.ForkClass.first [1,2] (exampleGraph [1,2] 1 2 0 3 2 false) 3 0
#eval Envelope.ForkClass.first [1,2] (exampleGraph [1,2] 1 2 0 3 2 true) 3 0
```

The panels contain three and six words. The last two calls return lengths four and five. The proofs are `horizon`, `dag`, `cap`, `sharp`, `isolate` and `exactBudget` in `Envelope.ForkHorizon`. The budget counts visible test words. It excludes native allocation, physical graph access and binary packet costs. Changed fixture graphs are synthetic.

```sh
python3.13 -B research/lean/forkcap_controls.py
python3.13 -B research/lean/library.py check Envelope.ForkHorizon.exactBudget
```

The first command audits the proof closure and runs the controls. The second independently checks the closure.
