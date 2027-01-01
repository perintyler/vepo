# Two winner questions decide fork membership

Given a visible set of N ≥ 2 distinct ports and an invisible target i, the reference graph has one edge from each port to i. Class membership means that any legal future extension gives equivalent history observations. On the original graph the criterion is threefold. Every port points directly to i. No smaller invisible ID is a direct parent of two different ports. No port reaches a different port.

## Questions and cost

Use a common rank order, unit directed edges, zero self distance and least ID on ties. Reserve fresh ranks starting at T above all visible IDs, the target, all visible walk destinations and all old edge sources. The last condition concerns concrete edge insertion. Use k = h+1 for a DAG with h ≥ 1 hidden slots including i, or k = h+2 when cycles are allowed and h covers hidden edge destinations. Set L = max(N,k).

| Ask whether i wins on | Fresh rows | Edges |
|---|---:|---:|
| One [threshold packet](FORKGATE.md) over the whole visible list | N+3 | 2N+2 |
| L tips, each omitting one port or none | L | N(L−1) |

Accept if both answers are yes. The first packet checks a score of N and hence every direct link to i. In the second packet, each port is omitted exactly once. Any two ports together cover all tips. A smaller shared parent ties i at 2L and wins. Each visible port y can be reached directly from all but its omitted tip. A path of length d from another port to y gives a score at most L+d. The horizon guarantees a short enough crossing if there is any. On a member, the omitted tip cannot reach y and no smaller hidden candidate can tie.

The first packet uses a fresh root. The second permits high parent counts and can include comparable parents on a failing history. Both are legal under the stated extension rules. The packet sizes measure rows and edges. Ranks can have gaps. No bound on execution time follows.

## Replay

```lean
import PooledCost
open Envelope Envelope.ForkPool
#eval pairBits [2,3,4] [(2,1),(3,1),(4,1)] 5 1 3
#eval pairBits [2,3,4] [(3,1),(4,1)] 5 1 3
#eval pairBits [2,3,4] [(2,1),(3,1),(4,1),(3,0),(4,0)] 5 1 3
```

Expect (true,true), (false,true), (true,false). `pairBits` adds the second packet after the first on the same graph. `run` proves both inputs survive maximal reduction. `check` and `checkCycles` prove the result for the two horizons. `KeepTrial.startAt` can select T by inspecting the graph when no reserved block is provided.

## Why one can fail

Theorem `optimal` concerns fixed lists of legal questions on the original graph. Each question can add any finite acyclic fresh graph with old parents restricted to visible ports, then ask about any word of length at least two over visible or fresh IDs. It can observe the winner and cost or an absence. Allow arbitrary repetitions. Domain uses ports and target below B ≤ T, with an exposed graph bounded by T. Hidden endpoint slots include the target.

With N ≥ 3, h ≥ 2 and an available invisible j < i, the exact minimum is two. Delete the edge from one port x to i. In a separate rival, keep the model and add edges to j from every port except x. If the deletion changes the answer, the original winner had to be i and its winning total is no longer attainable after deletion. Every route to j in the other rival translates into a route of identical length to i after deletion. So j cannot upset that original winner. This works for arbitrary extensions and even for a scored response. The two questions above use just the winner bits. Their count differs from [old word tests](FORKLOSS.md) because new tips can pool visible parents.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkPool.costs
python3.13 -B research/lean/forkpool_controls.py
```

The second replay rebuilds the closure and runs five controls. Disposable Vepo data supplies the initial graph. Insertions and observations are modeled locally.
