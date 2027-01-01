# One global check for a box of revisions

Keep the graph, feasible route set and masks fixed. Allow every edge duration to vary independently in an integer interval containing the observed value. Compare either the Pareto triples or the entire relation between those triples and their realizing routes. Work and span are monotone in every duration. The touch-pair score is fixed per route.

Let F be the verified central frontier. Call an edge fixed if its interval is a singleton. A route is fixed if all its edges are.

* The triples survive throughout iff each has a fixed witness and every route at the all-low corner has costs at least some member of F coordinatewise.
* The full relation survives iff every observed winner is fixed and every other route is strictly dominated by some member of F at the all-low corner.

For necessity, a route realizing f at the high corner costs at most f at the low corner. Low-corner stability puts some g in F below that low cost. Incomparability forces equality throughout. In particular the sums of durations agree. Nonnegative high-minus-low differences imply each duration on the route is fixed. The strong version applies to every old winner. Sufficiency follows by monotonicity. This addresses exact preservation of whole families under simultaneous revisions, related to [post-optimal robustness analysis](https://ideas.repec.org/a/eee/ejores/v229y2013i1p29-36.html).

## Implementation

Verify the central points and reconstruct their route languages using ATLAS. Map product edges to original jobs and sum their use counts, since each path uses each original job at most once. The union of all winner edges blocks any discount on it. Increasing one edge changes the objective set precisely if it occurs in every route of some frontier point. For a batch, filter each old language to test for an unchanged path. Single-edge tests cannot replace this step.

For remaining discounts verify the gap boxes at the all-low corner. If every old winner is fixed, old counts at the reported caps can only grow. Once all gaps are empty, equal counts certify the same realizing routes. With only increases, no new global cost solve is needed. This concerns the route relation. Serialized product-state labels or ranks are outside the observation.

## Safe individual permissions need not compose

Sol range278 supplied the following independent-set construction. Orient graph edges by increasing vertex number. A route visits a nonempty directed path of vertices. Its entry and exit each cost four and touch the corresponding vertex file. Each vertex job touches a common file and costs two, independently reducible to one. Each transition costs one on a fresh file. Add two fixed alternative paths of durations (8,1) and (4,4,4), using distinct fresh files. Finally append a zero-duration edge touching the complete alphabet to every route. This enforces the exact target and adds one pair for each preceding touch without changing work or span.

The fixed points are (9,8,2) and (12,4,3). A single-vertex path has span eight, work at least nine and four pairs. A two-vertex path has span four, work 13 minus its discounted endpoints, and six pairs. It escapes domination exactly when both endpoints are discounted. Longer paths have work at least 13, span at least four and more than three pairs. Thus both stability variants allow precisely independent subsets. Finding the maximum number of permissions is NP-hard even with these one-unit changes. On explicit route lists it suffices to supply the singletons, pairs and fixed alternatives. The size decision problem there is NP-complete by the endpoint check. No polynomial verification claim for general implicit instances.

## Checks

Run python3.13 -B -m unittest test_stability. Compared the endpoint test against all assignments of three varying durations on 160 seeded graphs. These trials included 91 unstable and 69 fully stable cases. Dedicated ties exercise value-only stability. All 1,098 subsets on all 75 simple graphs through four vertices agreed with independent sets and direct recomputation.

On the 264 workflow with the 277 report, 261 of 575 original jobs occur in some optimal route and 222 are compulsory for at least one point. Thus 353 jobs can individually be made slower without changing the triples. Any simultaneous increases on the 314 unused jobs preserve even the full relation. A one-unit reduction on all 288 positive unused jobs changes the frontier. Next characterize exactly which subsets can safely receive independent discounts.
