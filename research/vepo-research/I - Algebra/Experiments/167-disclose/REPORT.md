# What do independent authors need to disclose about transfer costs?

Fix n≥2 named regions and deadline D≥7. A bundle is a nonnegative integer matrix of counts of independent unknown leaves moved between regions. Loops are allowed. Each author uses fresh proper input and output slots, so combination adds matrices. Include two public local transfers per active region to ensure the hypotheses of LOCALITY.md. Future authors may add arbitrary bundles and new regions. Observe **minimum work by the deadline**, with the known four edits per active region for public transfers subtracted. Equivalence here concerns future prices only. It does not identify file values, executable scripts or behavior under different observers.

This is an instance of optimization over valued structures. [Carbonnel, Romero and Živný](https://www.cs.ox.ac.uk/Stanislav.Zivny/publications/crz18focs-preprint.pdf) compare optima over varying right-hand structures. Here the level cost is fixed, names remain visible, and the varying contexts are nonnegative additions to the instance itself.

## The congruence

Write q = floor((D−4)/3). Use q+1 levels, both extremes occupied. If fewer regions exist, compress the used levels preserving order and extremes, exactly as in LOCALITY.md. At assignment h the price contribution of edge i→j is

    2 + floor((h[j] − h[i])/q).

Minimizing this sum gives the observation. Let m be total transfers and b the incoming minus outgoing counts. The following data are necessary and sufficient for equality under *all* future additions.

| deadline | complete data | independent integer coordinates d |
| --- | --- | ---: |
| 7–9 | m and b | n |
| 10–12 | m, b and every unordered off-diagonal pair total | n + n(n−1)/2 |
| 13 onward | m and every directed off-diagonal entry | 1 + n(n−1) |

The coordinates add. At q=1 the contribution beyond 2m is the dot product of b and h. At q=2 twice that excess is the dot product minus the total weight between odd and even levels. At q≥3 use the formula directly. In every case the placement of loop mass disappears. These identities prove sufficiency, including arbitrary extension on new names.

## Necessity by forcing a price

Every assignment on the old names can be made optimal by legal new transfers. Introduce q+1 fresh anchors and a path from anchor q down to anchor zero. A weight-w link costs at least w, with equality precisely for strict descent. Pin an old name to level j with links from anchor j+1 to that name and from it to anchor j−1, omitting nonexistent anchors. Set w = 2B+1 for a bound B on original mass. Satisfying every link is feasible. Violating even one costs more than the entire possible variation of the old price. Subtract the known pin cost to recover the original price at the chosen assignment. Thus no difference invisible under all additions can survive an assignment test.

The implementation uses exactly d such probes. The all-zero assignment recovers 2m. At q=1 a singleton at one recovers a coordinate of b, omitting the last since they sum to zero. Otherwise each singleton at one gives minus its nonloop outgoing total relative to the baseline.

* At q=2 place two names at one. The mixed difference after subtracting both singleton effects gives their unordered pair total. Omit one pair because the sum of these totals equals the sum of nonloop outgoing counts. Pair totals and outgoing counts recover b.
* At q≥3 place i at one and j at two. The same mixed difference gives exactly the directed multiplicity i→j. A singleton at two has the same effect as one. Omit one destination per source and recover it from the row total.

The implementation provides additive summaries, price evaluation, probe generation, decoding for consistent replies and an explicit separating extension for inequivalent bundles. The difference between a directed cycle and its reversal is invisible through twelve rounds. Thereafter a pinned addition can expose it.

## How many numbers or bits?

The dimensions in the table are genuine ranks. Loop mass provides an independent total. Directed off-diagonals are independently variable in the last case. For q=2 edge totals are freely variable over the rationals and antisymmetric changes along a spanning tree provide n−1 independent imbalance directions. The same tree suffices at q=1.

For fixed n and q and known mass bound B, the minimum worst-case deterministic one-way information is d log₂ B + O(1) bits as B grows. Store the bounded integer coordinates for the upper bound. For the lower bound select d independent unit edge columns of the summary map and allow each multiplicity from zero through floor(B/d). Their summaries are distinct. Any collision in a purported message would fail on a distinguishing extension.

Even adaptive exact-price queries need at least d replies for all sufficiently large B. At each node subtract the optimum for the extension alone. The remaining integer lies in [0,3B], regardless of how many fresh vertices or large weights the query introduces. Hence d−1 replies cannot separate the preceding family. The d-probe reconstruction is sharp in this model. Without a mass bound, an initial unaugmented price upper-bounds m, giving a d+1 upper bound. This argument leaves its exact necessity open.

## Checks and limits

Run python3.13 -B -m unittest test_disclose. All 512 binary three-region matrices gave 118, 252, 256 and 256 equivalence classes at q=1 through 4, matching full assignment tables and decoding. Constrained minimization verified all basis pins for a five-transfer example at q=1,2,3. A pair of three-cycles had equal unextended price 17 including the public guards and prices 88 and 89 after the same extension at q=3. Both extensions were compiled to equivalent guarded programs.

Using the 249 first-parent commits at d6036f206787580a4b0f6d8548b43e1579589ecf as regions, successive changes of each path gave 1,324 directed links at 774 distinct ordered pairs. Eight synthetic authors supplied disjoint source partitions. Their sums agreed with joint compilation of the summary and 25 independent assignment checks per deadline class. Coordinate counts were 249, 31,125 and 61,753 with 94, 1,017 and 775 nonzero respectively. For this sparse workload transmitting the edge list can be cheaper at the longer deadlines. Coordinate rank is a worst-case measure. These tasks do not measure bytes on a real coordination channel or the cost of generating physical file operations.

Sat Dec 19 21:25:49 UTC 2026 parent 2d971d123d4e8495de230d9528315139404d73419ef394dc0ddf1d2afdb4fed8 new 177a2f65db0bbe502ec1e6c16cdc4b388931f731b57b3c1d28b6d87fd03fda2a op 3390. Clean CLI MCP 2bb27f6. Verified 424 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 441 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol disclose_review confirmed pinned contexts and adaptive lower bound. Next small interfaces.

Evidence manifest SHA-256 7f79e57d7f5badf74c02eb8b8b95cb3ba509ed234ca634ca04e92bfe47044bcf.
