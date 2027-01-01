# Choosing a migration order under uncertain demand

Use the whole-file batches, lexical rule and spelling observer in [ATOMIC_ORDERS.md](ATOMIC_ORDERS.md). Minimize the largest weighted count of cache misses at any batch boundary. Demand is fixed during migration. This experiment uses syntactic proxies and includes parser recovery. The tool reads trusted revisions and returns paths. It makes no changes to the sources and gives no assurance of successful binding, builds, behavior or runtime performance.

## Run from the Slot

With CPython 3.13 and the parser inputs in [MIGRATION.md](MIGRATION.md)

    proof=$(mktemp)
    python3.13 -B research/possibility/workload_orders.py --pair 126 > "$proof"
    python3.13 -B research/possibility/workload_orders.py --pair 126 --check "$proof" --mix 19 0 4

Use --refs OLD NEW with full IDs, or --all for order_pairs.json. The three nonnegative integers specify relative weights with positive sum. For each recognized function spelling the three coordinates are

1. One.
2. One if a recognized call in crates/vepo-cli/ uses that terminal spelling at either endpoint, zero otherwise.
3. One plus floor log base two of one plus the total recognized calls to that spelling at both endpoints, capped at four. A call in an unchanged file counts once per endpoint.

## Read the result

When the mixture is known, selected.order contains an optimal sequence of batches and selected.peak is a numerator and denominator. The list plan.menu indexes the minimum number of stored orders sufficient for all mixtures. Each path's peaks are the maximal prefix vectors. Its score is the largest dot product with the normalized workload. To query an already verified plan in memory use workload_orders.select(plan, weights).

When the mixture is unknown, plan.robust indexes one fixed order minimizing worst additive regret relative to the best order at each mixture. plan.worst gives one maximizing mixture in relative weights and plan.regret is an exact fraction. Path orders index plan.batches. A robust path can lie outside the adaptive menu. For instance three paths costing 4x, 4(1−x) and 3 have worst regrets 4, 4 and 3. The third is never optimal at a known x in [0,1]. Neither objective breaks ties by total cost.

Replay rebuilds source graphs, weights, lexical groups and the proof for plan. Observer and work counts and optional selections are regenerated diagnostics. Use the same revisions and tool version.

## Why a short list suffices

First obtain representative orders such that every possible legal order has one representative pointwise at least as good over the whole workload triangle. Thus either side of the regret comparison can be restricted to representatives. Every member of any exact menu can also be replaced without increasing menu size.

Through twenty groups use dynamic programming over feasible prefix sets. At a given set, keep each path's incomparable maximal vectors as a label. Delete A when every vector in label B is bounded above coordinatewise by some vector in A, retaining one copy on ties. B costs weakly less for every mixture. Extending by the same suffix preserves this inequality.

For larger cases begin with best insertion on each profile. Select a nonempty core. Every order crosses some edge where j changes last in that core. Branch on the other groups before and after j, respecting prerequisites. For both sides, count each root already forced to miss by a required old intersection and an excluded new member. These give lower vectors U,V. If every maximal vector of one stored order lies below a convex combination of U,V, that order is no worse than any completion for every mixture. Each vector can use its own coefficient. Intersect three closed intervals to test existence. At uncovered complete edges try splitting seed orders on the edge and inserting j. Replay checks coverage from the final orders alone. Core zero denotes the small dynamic program, which replay recomputes.

## Exact geometry

For any candidate, maximize its score minus a competitor's score over all mixtures and competitors. Fix one candidate vector and a region where one competitor vector maximizes that competitor's score. The difference is linear on this closed polygon. Check simplex corners, two-way ties on edges and three-way ties in the interior by homogeneous line intersections. Evaluate actual regret at those points and minimize over candidates.

For each distinct vector v split the triangle by comparisons with v. Within each open cell all comparisons are fixed. Where v gives the optimum record the set of attaining representatives. Probe both interior sides of every line segment between successive intersections using infinitesimal offsets, including the simplex edges on their inward side. Each full-dimensional cell has such a side. A menu must hit every recorded set. This also suffices by continuity on their closure. Try subsets by size after taking mandatory singletons.

## Limits and evidence

On sixteen retrospective Vepo pairs, eleven need one order. Pairs 604, 021 and 216 require two, 192 requires five, and 126 requires eight. On 126 separate pure workloads give minimax regret 5 while the full triangle requires 140/23. On 021 select the CLI-favoring order when the normalized CLI weight exceeds 5/6. Either works on the boundary. The two orders describe the optimum over all mixtures and all legal schedules without materializing the schedules.

These are finite development results. The number of incomparable labels, assignments and menu subsets can grow exponentially. The program can stop without a certificate, including at 120000 nonempty ideals, 350000 cumulative labels, 256 surviving labels at a node, 200000 crossing nodes, 200000 cell probes, or two million subset trials. It inherits the parser and migration limits. Operation counters exclude some construction and verification work.
