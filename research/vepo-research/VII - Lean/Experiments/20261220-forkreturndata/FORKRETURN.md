# What changes if parent links can form cycles?

At the [2N distinct input limit](FORKSKEW.md), allowing a sufficiently long return from i can increase the exact raw price. Let C=min(h,T−N) include the target i, and m count ports ranked after i. Use

    P(k) = 2N                           if k ≤ N
           N(k−N+1) + m                 otherwise.

Under Space and B≤T the following two families have exact prices for a fixed deciding question. Both assume bounded exposure below T. Only hidden vertices on paths between distinct ports need to be covered by i plus fewer than h other labels.

| Family | Price | Extra positions over the DAG price |
|---|---:|---:|
| If the direct-parent conditions hold, i cannot reach any port | P(C) | 0 |
| All graphs with the stated cover | P(C+1) | 0 if C<N, m if C=N, N if C>N |

`quietPrice` proves the first case. `optimal` also proves the second price for separating questions. These are family bounds. A particular graph with a return can still be classified correctly at the smaller cutoff.

## Exact condition on a graph

For a sufficiently long chain, the mixed question at K=N+r+1 is correct precisely when the direct-parent conditions imply that any crossing between distinct ports has a witness of length at most K somewhere among the ports. This is existential across all pairs. If another short crossing already rejects a graph, an invisible long path cannot change the verdict.

The worst case starts with all port links to i. Add just a path from i through C−1 spare hidden ranks to y. The shortest crossing to y from another port costs C+1. All intermediate candidates lose to i, so only y can improve the winner.

## Replay

```lean
import ReturnPlan
open Envelope
#check ForkReturn.chainCondition
#check ForkReturn.cyclic
#eval ForkReturn.run [2,4,6] 8 3 5 (ForkReturn.loop [2,4,6] [0,1,5,7] 8 3 6)
#eval ForkReturn.run [2,4,6] 8 3 6 (ForkReturn.loop [2,4,6] [0,1,5,7] 8 3 6)
```

Expect true then false. The last numeric argument of `run` is the actual cutoff, so use C+1 for the full family. The graph has a six-edge crossing via i. The executable trims old edges at T. Its correctness assumes the stated coverage, Domain, B≤T and bounded exposure. Only the old parent edges and order are acquired from a disposable Vepo fixture. Every return path is simulated.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkReturn.cyclic
python3.13 -B research/lean/forkreturn_controls.py
```
