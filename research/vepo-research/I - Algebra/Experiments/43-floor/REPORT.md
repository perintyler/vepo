# Charging the opposite path at an ancestry cut

Use 03's finite unit parent DAG. Revealed outgoing rows are final. Pending sinks may gain outgoing edges and fresh vertices with arbitrary tie order, keeping a DAG. Two distinct tips and positive multiplicities. Preserve ordered maximal tips, the minimum weighted distance sum common ID on both tips, and the unit version on the maxima if both remain. Least ID wins. Empty sets yield absence. No score, error, timing, integrity or unopened row observations. Incomparable tips require equality of their reachable pending sets, by the direct edge to the other tip criterion of 03. Known comparability persists.

Let m_s be one plus the minimum revealed distance from s to a pending vertex, infinity allowed. Assume a current winner w for each required objective. For a given objective reject if the sum of the weighted m values can tie or beat w, because a fresh earliest sink could do so. This accounts also for any old rival with two improved distances. For a rival x distinct from w with one improved distance, say from s, charge its revealed distance from the other tip t. Maximal tips cannot be common. For any remaining x lower bound the improved distance by one plus the minimum distance from s to pending vertices outside a proved subset of x's revealed ancestors (including x). Reject if even that optimistic score with x's ID beats w. Repeat both directions and both objectives. The winner itself may improve. If any winner changes then some rival beats even its old score and passes these necessary attack conditions, proving soundness. Abstain on missing winners here, although the exact control can decide some such cases.

For the chain variant, follow the unique outgoing edge from t while there is one, including the stopping vertex. Every vertex on this path reaches every pending vertex reached by t. For each of these candidates use the minimum over pending vertices missed by t. For others use m_s. For the tree variant take t's BFS spanning tree. A candidate reaches at least the pending vertices in its subtree. Compute minima outside each subtree by preorder intervals and prefix and suffix minima, including missing vertices separately. The tree covers the chain. Both variants require linear time and space on the revealed graph, also in aggregate over the powers of two checks of 27 because tips are fixed, edges capped by four times expanded rows and every discovered vertex is an endpoint or tip. Use an iterative tree traversal for deep graphs. The finite Python reference uses recursion. Related [DAG reachability indexing](https://arxiv.org/abs/1611.02506) uses chain decomposition. The extra step here is charging a rival-specific weighted lower bound against a changing optimum. Fresh Sol floor_review independently supplied the spanning-tree rule and an alternative two-pass computation.

## Tests

Python 3.13.12. Delta c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315, clean CLI/MCP 2bb27f6. Git d6036f206787580a4b0f6d8548b43e1579589ecf. From Slot 19 with X the Algebra Experiments directory run

    export PYTHONPATH="$PWD/research/delta-algebra:$X/26-frontier"
    python3.13 -B "$X/43-floor/probe.py" | diff - "$X/43-floor/results.txt"

37,080 four-vertex tests, three tie orders, every forward edge subset, nonempty subset of sinks pending, ordered distinct pair and five weights. Checked against 30's exact completion verifier, including incomparable failures (omitted in histogram). The tree gained 16 positives over chain, and full reachable exclusions gained another 48. Neither relaxation is exact. Even full exclusion missed 1,890 exact positives in the post-head histogram including absence. A minimal limitation is two disjoint final singleton tips with an unrelated pending sink. There is no winner, yet every completion agrees.

469 Git commits and 106 ordered merge-parent queries per panel. Synthetic repetitions and edge permutations. Each data line gives order, weights, calls, baseline 02 reads, then six reads, six additional BFS edge counts, six probe counts. The six variants are 27, no exclusions, chain, tree, full exclusion ignoring possible winner improvements, and exact. The BFS counts exclude further work for exclusions and exact comparisons. These are modeled row fetches under identical scheduling, with final accepted results checked against complete history. No native invocation or speed claim.

|order|weights|27|no exclusions|chain|tree|exact|
|---|---|---:|---:|---:|---:|---:|
|natural|1,1|3338|3306|3306|3306|3306|
|natural|257,1|5755|4476|4035|4035|3370|
|reverse|257,1|7508|5670|3839|3839|3273|
|sorted|257,1|7029|5293|4113|4113|3334|

The chain saved 48.9% on the predicted skew case. It reduced modeled extra BFS edge visits there from 24,465 to 11,549. All fifteen panels tied chain and tree. Full exclusion tied exact across all panels. This favors charging the opposing distance first and targeting only the few remaining threats. The next questions are why unrestricted exact eligibility is difficult and whether attack structure admits a fast exact algorithm without bounding number of exits.

Evidence manifest SHA-256 e6bc9e9415d2e4d3f79ded9b7a97fed74b759ddeef1697c38e3c0023a4b3d639.
