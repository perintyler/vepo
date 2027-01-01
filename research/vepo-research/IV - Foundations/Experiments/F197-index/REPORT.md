# Maintaining evidence under contention

An architecture maintains subset sums of arbitrary independent nonnegative measures of n ordered artifacts. Each point change touches at most u records. Every prefix total is the sum of at most q records. Thus their supports partition the prefix, as can be checked on unit input vectors. Concurrent updates require disjoint incident record sets. Assume one round per update when scheduled this way. This models a mutable index with exclusive writes and no combining. It does not assert that Vepo uses in-place mutation.

Without contention the maximum n is binom(u+q,u)−1, even for arbitrary subsets. This is [Theorem 3 on local rectangle covers](https://page.math.tu-berlin.de/~felsner/Paper/loc-bip.pdf), applied to the triangular incidence matrix. Each record contributes its support times the set of queries using it. The maximum number P of simultaneous edits is at most q, since the full prefix uses at most q records and each can serve at most one member of a concurrent set. Both maxima can be attained together.

## The extra price of a full update pass

If all records are intervals, the exact maximum number of entries permitting a full update pass within h rounds, for positive u,q,h, is

    F(u,q,h) = Σ_{j=1}^q min{h,binom(u+j−1,u−1)}.

A record with more than h members makes the pass impossible. Conversely if every interval length is at most h, assigning positions to rounds by residue modulo h works, as each interval has distinct residues. Thus the aggregate measure of contention has a precise combinatorial interpretation here.

For the upper bound find the longest stored initial interval [1,r]. A singleton is necessary, and r≤h. On the suffix after r erase the first r coordinates from every record. Any prefix crossing r used at least one interval containing the first position. This interval disappears entirely, leaving at most q−1 records. So the extremal size is bounded by h plus the previous extremal size at q−1. It is also bounded by binom(u+q,u)−1. These bounds imply the formula inductively. If the newest summand is below h, so are all preceding ones, and their sum is the unrestricted bound. Otherwise use the suffix inequality.

For construction put a block of length min{h,binom(u+q−1,u−1)} first. Store its total. For its interior proper prefixes use an unrestricted (u−1,q) construction truncated to length one less than the block, with no records needed when that length is zero. Every interior interval fits. Recurse on the remainder with parameters u,q−1,h. This uses exactly one record per entry. Prefixes ending after a block use its one total and the suffix index. Top-level blocks are disjoint and the conflict graph is precisely a union of q cliques. Their final positions give a simultaneous set of size q. Sol prefix_fair independently gave the unrestricted recursive construction and schedule.

For u=q=4, the 69-position optimum forces at least 35 rounds for a full pass despite the possibility of running four chosen updates together. The naive count gives only 18. The intervals in the construction have top block lengths 35,20,10,4. The result extends a familiar [stack compaction tradeoff](https://link.springer.com/article/10.1007/s00778-020-00638-1) to this explicit interval index model with bounded contention. These are structural costs and assumptions about what conflicts. Allowing additive updates to combine can change the conclusion.

## Tests and limitation

Run python3.13 -B check.py. The construction satisfied update loads, query path lengths, interval spans and independent endpoints over 684 parameter triples. Run interval.py for exhaustive predecessor search through u≤3,q≤4,h≤5. A prefix is a path of successive intervals. Choose one shortest final interval per endpoint, then the preceding shortest path remains available. The state stores recent shortest distances and remaining coverage via interval loads, enough to test all new arcs. All 60 optima matched.

The upper bound's initial-interval step fails for sparse subsets. Run sparse.py for unrestricted records. It tries all partitions at each prefix, adding each new record at its first use and checking per-position degree. The four infeasible examples just beyond the interval limit were (n,u,q,h)=(9,2,3,3),(9,3,2,5),(12,2,4,3),(14,2,4,4). Positive controls include (13,3,3,5). This search bounds record size only, a necessary condition on full-pass time. Counts 58373 structural units, 1912 interval states, 242412 sparse memo states excluding inner partition generation. Inference unknown.

Saved e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 2464950c1b3a9c970cf179ef060eb56a8b5cb868b077073021108aa8be9430c9.

Next determine whether arbitrary nonlocal summaries can surpass the interval formula, and how a known distribution of changes should affect the architecture.
