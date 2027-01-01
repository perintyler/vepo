# Keep an optimal grouping under concurrent execution

STUCK finds one order. What scheduling constraints suffice for a fixed grouping to work under **all** interleavings? Assume the execution discipline can add precedence to a finite job poset P. This refines scheduling only. The jobs, original readiness predicate, sender votes, and correctness requirements stay unchanged. Each job has unit duration for measuring depth. Count separately how many formerly incomparable job pairs become comparable, including transitive effects.

## Exact witnesses

Let L be the union of releases in a group. For each deadline D and c in L outside D, require c strictly below at least one element of D in the refined order Q. This suffices because every release then occurs by the last D job. It is necessary because in the absence of a witness, adding all D elements before c gives no cycle, and an extension can violate the window. This criterion covers a fixed grouping. A different grouping might work for different interleavings.

Peel in reverse rounds. In each round take every remaining P-maximal job whose witness requirements already intersect earlier peeled rounds. Only witnesses in strictly earlier rounds count. A stall precludes any refinement. Otherwise making earlier peeled rounds run strictly later than all subsequent ones gives a feasible order of height the number of rounds.

This height is minimal. In any feasible Q give each job its longest chain length starting there. By induction greedy has removed every job of rank at most k after k rounds. Its successors in P and at least one witness for each obligation all have smaller rank. This is parallel peeling of the GROUPING antimatroid, with a robustness requirement over all orders inside a round.

To minimize newly comparable pairs, branch on one unsatisfied requirement. For each witness candidate d add c < d and close transitively. Discard cycles. Keep only maximal candidates in D. If d < e then c < d would also imply c < e, so the weaker addition covers that branch. Every satisfying refinement extends one child. Cache identical closures and prune by acquired pairs or, optionally, by the minimum feasible height for the remaining problem. The search is exponential. Its objective counts transitive pairs, not just explicit additions.

## Evidence

Run python3.13 -B -m unittest test_flexible. The direct oracle enumerated all 19 labeled three-job orders and all 219 labeled four-job orders. Tested all triples of windows on three independent jobs and a seeded two-group input per four-job order, 1,549 cases. Checked 28,491 candidate refinements with 43,948 linear extension probes including early rejection. Height, minimum pair cost and minimum cost subject to optimal height matched.

On d6036f206787580a4b0f6d8548b43e1579589ecf recover a grouping by interval batching on the STUCK order. Original height is 164 and 2,805 pairs are incomparable. All prices are globally optimal by STUCK and UNSEEN. Height and lost pair counts below are optimal only for these recovered groups. The two pair minima with and without the height restriction coincide here. Two opposite tie orders per resulting layered schedule reproduced the same guarded plan and online price.

| teams | assignment | updates | witness requirements | height | lost pairs | searches without / with depth bound |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 2 | bands | 3 | 8 | 164 | 93 | 5 / 5 |
| 2 | random | 104 | 14 | 173 | 243 | 19 / 19 |
| 4 | bands | 12 | 6 | 164 | 113 | 5 / 5 |
| 4 | random | 188 | 19 | 167 | 319 | 23 / 23 |
| 8 | bands | 22 | 16 | 167 | 256 | 12 / 12 |
| 8 | random | 235 | 12 | 165 | 666 | 21 / 21 |
| 16 | bands | 44 | 12 | 167 | 153 | 14 / 14 |
| 16 | random | 263 | 4 | 166 | 237 | 6 / 6 |

Only two groupings retain original depth, contrary to the prediction. Depth and lost pairs can point in different directions. The eight-team random grouping loses 666 pairs while extending depth by just one step. These are scheduling constraints on a model, not wall-clock measurements.
