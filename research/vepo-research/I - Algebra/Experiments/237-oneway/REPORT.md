# A polynomial optimum for arbitrary one-way workflows

Let two teams execute arbitrary finite job orders A and B with additional dependencies from A to B only. As in RECHAIN we may impose acyclic local edges and recompile exact readiness on the refined poset. No bound on serialization. Write E for the original **foreign covers**, removing redundant input dependencies. Use a pair (x,y) to denote a producer x and dependent consumer y.

**Theorem.** The minimum directed changes equal the shortest vertex count of the following path on E. An empty set costs zero.

* Start at a pair with a minimal target among targets in B.
* End at a pair with a maximal source among sources in A.
* Allow a move from (a,b) to (c,d) when no (x,y) in E satisfies both a < x in A and y < d in B.

These tests are local. The middle test for a move does not compare b with d or a with c. Breadth first search works because any backward obstruction in a shortest solution would itself shorten the path. solve precomputes edge masks above each source and below each target. After transitive reduction, quadratic many bit-mask tests on masks of |E| bits suffice, plus local ordering. The resulting cross relation between the chains has nested neighborhoods. [Feder, Mannila and Terzi](https://www.sciencedirect.com/science/article/pii/S002001900900180X) study minimum edge additions to obtain a chain graph. Here the objective counts surviving generators, subject to original local precedence.

## Necessity

By RECHAIN choose two local extensions. All their cross dependencies are implied by surviving foreign edges. A demand (x,y) is covered by (a,b) exactly when x is at or before a on A and b at or before y on B. A path crosses only once. The survivors increase strictly in both orders, since any inversion or repeated endpoint would make one redundant. Their first target and final source meet the endpoint tests. A forbidden middle demand between successive survivors could not be covered by either side of that cut. Thus any solution gives a path.

## Shortest path splicing

Call the path pairs (a_i,b_i) in order. For indices i < j no edge (x,y) has a_j ≤ x and y ≤ b_i in the original local orders. Otherwise replace the entire segment i through j by that one edge. A smaller target preserves the incoming move, a larger source preserves the outgoing move, and the endpoint tests persist as well. Even if this produces a walk, removing loops gives a shorter path. For equal indices the same weak inequalities force the identical edge by the original cover property.

Taking the earlier or later pair as the candidate excludes repeated endpoints and backward comparisons of the selected sources or targets. Place those anchors in path order on each team. Place each nonanchor producer immediately after its last strict predecessor anchor (or at the beginning) and each nonanchor consumer just before its first strict successor anchor (or at the end). Sort each gap topologically. Gap placement respects both orders by monotonicity and the absence of backward anchor comparisons.

For any demand (x,y) the anchors covering its producer form a suffix starting at L. If x is an anchor use its index, otherwise use one plus the last forced predecessor anchor index, default 1. The anchors covering its consumer form a prefix ending at U. If y is an anchor use its index, otherwise use one less than its first forced successor anchor index, default the path length. Endpoint tests keep these indices in range.

Suppose L > U. There is a source anchor at j equal to L or L−1 with a_j ≤ x and a target anchor at i equal to U or U+1 with y ≤ b_i. The outer defaults cannot cause a failure. If j > i, splice. If j = i, equality of the edge forces L = U. Otherwise j = i−1 with both comparisons strict, forbidden by the move test. So all demands are covered. The constructed orders realize the path and attain the minimum even among protocols using unrestricted causal labels under RECHAIN. Raw noncover edges can invalidate the equal-index argument and are removed by the implementation.

## Evidence

Run python3.13 -B -m unittest test_oneway. For each pair of local sizes from one to three enumerated all naturally labeled local posets and all raw cross-edge subsets. Every constructed path matched the surviving covers. Independent rank scans over 212,970 order pairs on 27,074 inputs gave identical optima.

On d6036f206787580a4b0f6d8548b43e1579589ecf split the 249 jobs at every internal chronological cut. Across these 248 **alternative assignments**, 1,660 original foreign covers reduce to 364 covers after chronological chaining and 254 after optimization. One cut needs no notice, 240 need one and seven need two. Rechecked every cover set and recomposed the guarded target at nine sampled cuts. Seven of these nine schedules reached height 249. The split at 124 uses just edge 123→124. Minimum communication can consume the available concurrency. An exact tradeoff requires considering partial refinements and group approvals.

Sun Dec 20 01:38:20 UTC 2026 parent 395a78f0649027e4bb8c4086d6b93801b82fb5443cd569672e24c7cf122dba73 new e6638b6db2dc737fcdbdf5ffb1c4d95240329c2dbd612a5c9af001441863c4ce op 3510. Clean CLI MCP 2bb27f6. Verified 634 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 655 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol oneway_review challenged reversed bounds, verified splice after followup and supplied a raw-edge tie counterexample. Next optimize height with a single signal.

Evidence manifest SHA-256 2776f230b3506bb72f365d7199f4987ed619c6469b1e6d662d2502672770ded9.
