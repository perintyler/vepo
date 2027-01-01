# Retain a packing of disagreements

Use OPAQUE.md with one or several groups, asking whether every group
is internally constant. Give each equality block capacity one more
than its number of slots. A certificate is any multiset of known
disequality edges whose degrees fit these capacities. Parallel copies
of a fact need no further justification. With k blocks, c groups and
m packed edges, use debt k−c−m.

Every vertex cover must pay for all m edges when vertices cost their
capacities. The complement of an independent set is a vertex cover,
so this debt upper bounds the exact signed debt in OPAQUE.md. At
nonpositive debt, either some edge proves failure or k=c and all
groups are constant. When debt is positive, some group has fewer
packed edges than its block count minus one. It has two blocks with
spare capacity. Otherwise at least k'−1 blocks in that group of k'
blocks are saturated at capacity two or more, using at least k'−1
edges. In fact the free blocks occur in at least two connected
components of the positive packing support. Each connected component
on b blocks uses at least b−1 edges and a saturated one uses at least b.

Compare two free blocks of the same group. Inequality lets us add
at least one edge. Equality merges the blocks, keeping all incident
edges. Their combined load fits the joint capacity, one less than
the old total. Either response lowers debt. Deleting the old slot
of an overwrite loses at most one edge if its block survives. A
disappearing singleton loses at most two edges but also disappears
from k. Insert the new isolated singleton. Debt rises by at most
two, exactly the inspection budget available.

## Forest mode

Forest accepts a forest of known inequalities after contracting
equalities. It attains the exact current minimax cost. Saturate a
leaf edge up to the smaller of the two remaining capacities and
remove the leaf. This greedy packing equals minimum weighted vertex
cover by induction. For leaf weight a and neighbor weight b, if
a ≥ b one can always choose the neighbor. If a < b, every cover
pays at least a for that edge, plus the residual cover cost with
neighbor weight b−a. Conversely extend a residual cover by the leaf
if the neighbor was omitted. This also handles zero residual weights.
It is the forest case of bipartite matching duality, with vertex
capacities equivalently represented by repeated vertices. See also
[Egerváry duality in the weighted-edge setting](https://web.eecs.umich.edu/~pettie/matching/Sankowski-weighted-bipartite-matching-matrix-mult-journal-version.pdf).

When work remains, drop unpacked facts before choosing two free
blocks from distinct support components in one group. This maintains
a forest on either answer. The retained packing attains the incoming
optimum, so no extra worst-case comparisons are needed now. Dropping
facts can cost later. Even needed may forget such edges. A full
rebuild needs linear graph work per call to the packing solver with
ordinary expected dictionary costs.

## Incremental mode

Packing starts without facts, using any two available blocks in a
group and filling as many parallel copies as possible on inequality.
It may repeat certified comparisons and keeps no claim of maximality.
Slots of a smaller merging block and their incident records move
into the larger block. The sum of s log₂ s over block sizes increases
by at least the smaller size per merge, and decreases by O(log(n+1))
per overwritten slot. The sum is between zero and n log₂ n. Each
merge moves at most the smaller size plus one link records besides
the slots themselves. Total link creation is O(n+updates) because
storage is linear and overwrites remove at most two. Thus total
expected bookkeeping for initialization and q edits is
O((n+q) log(n+1)) under constant expected ordered dictionary
operations. Probes per edit remain bounded by two in the worst case.
This implementation trades information for cheap maintenance.

Independent Sol matching flagged a limitation. A star with three
singleton leaves and a center block of size two can pack all three
edges. Overwriting a center token drops its capacity to two. The
original star can remain connected even though its packing support
splits. The proof needs the latter. Even a maximal packing can lose
linearly in debt. On r disjoint four-vertex paths of singleton blocks
within one goal, take two copies of each middle edge. This is maximal
at 2r while both end edges doubled give 4r. Even maximum packing falls
short of weighted cover on triangles, so the forest restriction is
substantive.
