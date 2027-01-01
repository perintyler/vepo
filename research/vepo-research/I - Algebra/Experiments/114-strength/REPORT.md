# Which comparisons deserve more information?

On arbitrary integer labels allow a fixed set of equality probes at unit
cost and signed difference probes at positive integer cost k. A signed
probe (a,b) returns label[b] minus label[a]. The verifier can use arbitrary
decoding. This models instruments with different observation contracts.
Cost counts measurements with the specified weights. It excludes
constructing integer IDs, storage, arithmetic and decoding.

## A criterion for simultaneous obligations

For each required partition decide whether all its blocks are constant.
The family can for example consist of the prefixes in THREE.md. For each
partition take **all** signed edges and **only** the equality edges
internal to its blocks. They must connect every block, allowing paths
through other blocks. This is necessary and sufficient.

If any internal comparison fails, reject that partition. Otherwise these
edges all give exact differences, some zero. Sum along paths to decide
constancy. Conversely give each block a distinct multiple of three. If
a block is disconnected in this graph, add one throughout one component
meeting it. Signed results and internal comparisons are invariant and
cross-block comparisons stay false. Constancy changes.

Over binary labels equality alone gives the difference modulo two.
There the optimal number of probes is the rank of the join of the
required partitions, meaning positions minus components of their union.
Compare along a path per union component and decode by parity. For the
lower bound use the all-identical input and flip one query component.
This lower bound even applies to the all-equal branch of an adaptive
algorithm. This resolves the alphabet qualification in THREE.md.
For larger finite alphabets the mixed criterion above remains sufficient
but its necessity can fail. On labels 0,1,2 test a pair of equalities
a=b and c=d jointly. Measure c-a, d-b and compare a=d, b=c.
Unequal differences reject. For common difference zero use either
equality. For absolute difference two there is just one possible
ordered pair. At absolute difference one the two possible ordered
pairs overlap at one endpoint, so a cross equality means reject.
The criterion would reject these probes as insufficient.

## Individual obligations and a dual certificate

Let E be a simple graph of equality outcomes required individually.
Each partition then has a single nontrivial two-position block. Every
edge of E needs either a direct comparison or endpoints in the same
signed component. This follows directly from the unbounded
integer criterion. For bounded alphabets do not assume this lower bound.

For a set A of demands let r(A) be its graphic rank. Under the arbitrary
integer contract the optimum is

    min over A contained in E of k r(A) + |E minus A|.

Take A to be all demands internal to signed components to get the lower
bound, even allowing signed measurements on nondemanded pairs.
Conversely measure a spanning forest of A and compare the rest.

This is the rank of the union of k graphic matroids. See
[Edmonds on matroid partition](https://upload.wikimedia.org/wikipedia/commons/2/2d/Minimum_partition_of_a_matroid_into_independent_subsets_%28IA_jresv69Bn1-2p67%29.pdf)
and REPRICE.md for the intersection algorithm. The reduction here lets
a verifier choose its measurement type and produce an independently
checkable packing certificate.

Create k copies per edge. On one side allow at most one copy per edge
(parallel elements on private vertices). On the other use k separate
graphic forests, one per copy index. A common independent set packs
disjoint forests. Every such packing has at most k r(A) edges inside A
and at most |E minus A| outside. Plan.certified checks disjointness,
acyclicity, membership, coverage and the matching lower bound directly.

Apply the augmenting routine of REPRICE.md. The final reachable set
consists of entire copy classes. All unpacked demands have every copy
a source. For a packed demand a reached selected copy reaches all
alternatives, and any reached alternative could only be reached through
the selected copy. Thus for A the reached demands, the dual sum is
|E minus A| on the first side plus k r(A) on the second. Use the
components of A. If k exceeds the number of vertices, capping copies
there still allows packing every edge by assigning it to a star at its
smaller endpoint. All comparisons alone are then optimal and A is empty.

## Incidence

The reached components refine the signed components of **every**
optimal plan. For any optimal plan, take B to consist of all demands
internal to its signed components. The packing bound at B is tight.
Every unpacked edge lies in B and every packed forest spans B with
its edges in B. Thus exchanges from a reachable copy of an edge in B
along a forest path stay in B. First-side exchanges stay within a
demand. This proves containment by induction on reachability.

Use paths by default. They minimize peak signed degree among all
optima, since a component of size at least three forces degree at least
two in any coarser solution. Components of size two force at least one.
To minimize total unweighted incidence within these fixed components
use balance=True. Give each nonsingleton member its external comparison
degree plus one mandatory tree incidence. The remaining size minus two
incidences can be distributed arbitrarily by a Prüfer sequence. Allocate
one at a time to a currently lightest member. A smaller maximum would
violate an initial load or the total capacity below that maximum.
This last claim is conditional on the partition. A tree with many
leaves can beat every path, for example when three members have high
external degree. No global total-incidence optimum is claimed.

Use plan(pairs, price).evaluate(equal, difference). The result maps
normalized distinct pairs to booleans. plan ignores self-pairs. The
routine spans checks the general partition criterion on valid indices.

## Algebra 114 evidence

Sat Dec 19 17:40:55 UTC 2026 Slot 19 Git d6036f206787580a4b0f6d8548b43e1579589ecf.
CLI MCP 2bb27f6. Parent 982ba1a83544637dfb40233e1398e800fb5c9d716f8544893a77828b9f4b79cb, saved 1c5e30040e5c32d256e9c4518a39995a74a743de3ff13b8209dc600c411eeb0f op 3295.
MCP digests matched and Slot sync audited 263 paths including
260 retained. Scoped Vepo check passed fmt only, host lock warning.
258 direct Python tests passed. Run python3.13 -B -P on oracle.py
and panel.py with PYTHONPATH research/delta-algebra then 62-series,
50-anchors, 66-discover from Slot. Both exact replays matched.

1252 graph and price cases over all graphs up to five positions,
k=1,2,3 through four and k=2 at five. Enumerated 1061074 choices
of signed subsets, even nondemanded pairs, completing with required
cross comparisons. Optimum cost, finest partition, minimum signed
peak and within-partition balanced peak all matched. 320 transcript
checks over three slots and seven symbols. Fresh Sol strength validated
formula, found the ternary example and proposed an incorrect path
optimum. See validator.md. Counterexample incorporated in unit test
and corrected by Prüfer decoding. Inference costs unknown.

For the 96 Git line panel demand each aligned comparison outcome for
the useful masks independently. This is stronger than just obtaining
a single failure witness. Integer IDs computed by line interning only
for simulation. At k=2 on 71 reversals, 6604 weak plus 311 signed
cost 7226 vs 7461 weak or 13234 signed cost. Beat the better uniform
plan in 3 cases. 71 split cases tied all weak at 5056. Full half-weight
mask expansion on 15 small cases per variant tied all weak, 272 split
and 307 reversal. No estimate of actual wall time or ID creation cost.
Next classify the finite-alphabet obstruction for mixed verification.

Evidence manifest SHA-256 cc47fbf6ab2dec2bc56ec73f42bcb070ed6cf81910b2c6626128d38512a93a00.
