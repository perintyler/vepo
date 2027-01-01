# Two feedback batches cost three quarters of the board

Given one fault in every row and column of a complete n by n file panel, recover every label by deterministic entry queries in two simultaneous batches with one intervening feedback step. The worst-case optimum is

    (3/4 + o(1)) n².

One batch costs (n−1)², and unrestricted feedback costs n(n−1)/2 by [learning a hidden matching](https://arxiv.org/abs/2507.03151). The two-batch upper bound reads floor(n/2) rows, then the square on the remaining rows and columns. The lower bound must handle arbitrary first batches. A dense graph of remaining entries need not contain many usable matching alternatives. An upper triangular graph itself can have a unique perfect matching.

## Main argument

Let G be the initially unread cells. We will select equal sets of surviving rows and columns that admit a perfect matching inside G. Pair the other vertices arbitrarily and hold their assignments fixed. They may include further unqueried edges. The first responses will be identical on all full permutations using those fixed assignments and a matching inside the survivor subgraph. Count how many edges of G the last batch can omit.

Fix small ε>0. Use the bipartite form of the [regularity lemma](https://www.math.cmu.edu/~af1p/Teaching/AdditiveCombinatorics/SunsNotesonSzemeredi.pdf) on G with equally many equal-sized clusters on both sides, exceptional sets of size at most εn and at most an ε fraction of irregular pairs. Write l for the cluster count per side and m for their common size. Here l is bounded in terms of ε, independent of n. Discard exceptional, irregular and density below 10ε pairs. This loses O(ε n²) edges. A retained pair has positive edge count between any two subsets of sizes at least εm, and fewer than εm vertices on either side have degree below 9εm to its partner.

Choose a maximum matching of size k in the retained cluster graph. At most k(l−k) retained cluster edges touch unmatched clusters. In fact no two unmatched endpoints are adjacent. For each matched pair either its left endpoint has no unmatched neighbor or its right endpoint has none, otherwise one augments through that pair. This costs at most n²/4 file edges. Call each matched cluster's partner its home partner.

In each matched pair trim atypical vertices with respect to its home partner and equalize the two sides to size m−ceil(εm). All remaining vertices have large degree to their home cluster. For each retained off-diagonal pair of matched clusters reserve two disjoint edges, disjoint also from all other reservations. This is possible by positive density after the trimming and removal of O(l) vertices per cluster. Per home pair the number of reserved row endpoints need not equal the number of reserved column endpoints. Omit further arbitrary unreserved vertices on the larger remaining side to equalize the two unreserved counts. This costs at most O(l) per cluster. Keep the reserved endpoints as survivors. The discarded edges from these operations are O(ε n²)+O_l(n).

Each unreserved home pair has a perfect matching. This remains true after removing two vertices from each side or after replacing two by previously reserved vertices from the same cluster. Indeed both sides have size m−ceil(εm)−O(l), minimum degree greater than 2εm for n large, and every two subsets of size ≥εm have an edge between them. Hall follows by minimum degree for small sets, by the existence of an edge to the complementary non-neighbors for intermediate sets, and by minimum degree on the other side for near-full sets.

Together with the reserved edges these matchings give a common first reply. Now any four-cycle on unreserved vertices within a single retained cluster pair can be switched. In a home pair remove the four vertices and complete the rest. In an off-diagonal pair replace its two reserved edges by either alternating matching on that cycle. Move the two original reserved row endpoints back to their home pool in place of the two cycle rows and do the same for columns in their own home pool. The pools have the same members for both alternatives, so complete them identically. Thus the two permutations differ only on those four cells.

The fixed final batch must hit every such cycle. A four-cycle-free bipartite graph on two m-sets has O(m^(3/2)) edges by counting pairs of neighbors and applying convexity. Hence all omissions within retained pairs, apart from the already charged trims and reserved endpoints, are o_ε(n²). In total the number of cells left unread is at most n²/4+O(ε n²)+o_ε(n²). Send n to infinity and then ε to zero. No effective small-n threshold is claimed.

## Checks and scope

Sol robust_match independently suggested regularity and a maximum matching on clusters. The two-edge reservation avoids any requirement that a tiny partition piece inherit regularity. This proof exploits freedom to pair omitted vertices in the original complete graph. It cannot be iterated directly in a residual graph with prior forbidden entries.

Run python3.13 -B check.py. Up to row and column permutations enumerate first batches, pruning those already costing the incumbent. Partition possible permutations by observed answers. For each class solve the static hitting problem on pairwise difference sets by branching on each position of one remaining difference. Exact optima are 1,3,6 for n=2,3,4. The last uses a 2 by 2 square first, then at most two further queries. These finite answers do not approximate the leading term closely. Run finite.py to check the matched-cluster edge inequality on every bipartite graph through four vertices per side. 2138 counted plan and hitting states plus 66066 boards and 66066 matching states. Inference unknown.

Saved cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest b8781d47548420505f788b615ec29ba50e627d55e41bc733039ea429672555aa.

Next seek a potential that survives several feedback boundaries and decide if the R-wave price is (1+1/R)n²/2 to leading order.
