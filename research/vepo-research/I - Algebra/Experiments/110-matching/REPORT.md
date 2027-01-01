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

## Evidence

Sat Dec 19 17:17:19 UTC 2026 Slot 19 op 3285 828d4be4b40e206f6079a2b4467e097e046629a3ec379829d42ff8cd9e26cf47 parent 52d80aa03052953125860488c6221dab38dffe9af08bb67b47b4da480c028c54, synced 248 retained and three new paths. Scoped fmt with lock advisory and 239 direct tests passed. Usage 57 guarded edits, one earlier missing read, no bypasses. Main verified 2bb27f6 at 17:16. Replay oracle.py capped.py panel.py using python3.13 -B -P from Slot with research/delta-algebra then 87 providers on PYTHONPATH. All saved replays matched. Sol matching independently checked loss of full forest information. The correction from full graph to positive support is recorded in PLAN.

Through five slots all 1,186 forest cases (1,088 cyclic cases excluded) matched exact greatest fixed point, 12,298 consistent outcomes, 780 safe. Packing checked 3,600 seeded updates plus 48,000 stress updates, including symmetry and load checks. Stress called 45,355 probes including setup, created 45,120 link copies and moved 19,450 member or link entries.

Git d6036f206787580a4b0f6d8548b43e1579589ecf, 1,591 reads 48,886,358 bytes. Capped 109 panel of 46 cases each, 736 updates per variant, Forest ties 100 on split (2,921) and uses 2,158 vs 2,387 on reversal, with 12 improvements and six regressions. Forest scanned 360,807 and 464,965 blocks respectively. Full 96 panel of 71 cases each and 21,148 updates per variant, Packing uses 25,280 on split (tied), 12,675 on reversal vs 22,895 in 100 (53 improvements, zero regressions). This includes 3,646 vs 4,550 setup on reversal. Packing created 22,771 links there and moved 782 entries. All actual answers agreed with full scans. These are operation counts only. One rank is essential to the proof. Next 111 considers hierarchical token goals and failure of static lower bounds.

Evidence manifest SHA-256 7a9d02354bb7fcbe606deb9bc484dc1b8d0bc5446fef1197f130d31c9228fdf8.
