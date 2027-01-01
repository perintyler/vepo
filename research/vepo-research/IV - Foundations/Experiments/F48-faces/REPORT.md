# Deciding which parallel probes cannot duplicate a trace

Verified R16 manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. In Computation's model choose histories from explicit word menus conditioned on total length. A deterministic observer branches on arbitrary binary predicates of one final byte at a time, returning the complete ordered trace, answers and a stable opaque leaf label. Every nontrivial subset predicate is allowed. Assume k reachable leaves known and require all receipts in exactly k calls. Duplicate occurrences producing the same text necessarily agree. We count planning and waves separately.

**Finding a guaranteed pair is polynomial in the menu input plus k. Finding the largest guaranteed batch is NP-hard even for one explicit menu of equal-length binary words. Knowing k need not allow any parallelism.** A guarantee means distinct fresh traces for every consistent observer. Full order is essential for exposing the remaining subproblems.

## Exact geometry

Maintain frontier nodes as in Computation R16. They are the unprobed reachable sibling prefixes of the observed tree. Each is defined by unary masks and has a distinct feasible text set X_i. All unanswered prefixes can be completed independently subject to the total R remaining leaves. Remove duplicate histories only conceptually. Every integer leaf count from one to |X_i| is feasible by recursively splitting two distinct words at a differing coordinate. Thus the minimum local count on X is

    a = max(1, R − sum of other frontier sizes).

For two distinct x,y in X, let H be the words of X taking only x_j or y_j at each coordinate j. Write e=|X outside H|. The pair is **safe iff e≤a−2**. Different frontier nodes are always safe together. A batch is safe iff every pair is safe, since one possible collision is enough to refute it.

Indeed a common leaf must contain H by the unary tests. Therefore at most e+1 leaves can coexist with a merged pair. Conversely test coordinate membership in {x_j,y_j}, continuing on success. Skip empty splits, stop early if the desired number of leaves is reached, or obtain a common cell H with sibling sets covering its exterior. Refine those siblings independently to any count up to e. This realizes every total through e+1. Sol face_geometry independently gave this exact criterion on binary words. At a=|X|−1 the obstruction is a box containing only its two defining points, analogous to [rectangle influence graphs](https://sarielhp.org/p/23/rect_delaunay/rect_delaunay.pdf) in a different geometry.

## Search without counting the language

Use the length-layered graph in R16 with each word arc expanded into letter arcs, including empty transitions between layers where needed. Unary masks delete disallowed emissions at their absolute position. Prefix feasibility is polynomial. Depth-first trie traversal with this feasibility check lists the first h **different texts** or exhausts them in time polynomial in input plus h. Histories for the same prefix are merged by reachable states. Stop counting other frontier sizes at R. If a=1 no pair in X qualifies.

For a≥2 call a symbol at a coordinate frequent if at least a−1 different words use it there. Decide each threshold by the same capped enumeration under one extra mask. Keep the union U of all words with any infrequent occurrence. Its size is at most length times alphabet size times (a−2). Every safe pair must show every frequent symbol at its coordinate, else at least a−1 words lie outside H.

Enumerate the cases for each endpoint. It can be a specific member of U or an unspecified word using only frequent symbols. In each case determine whether every frequent symbol can be represented and the two words distinct by a synchronous product of two copies of the word graph, restricted as above. Advance either through empty steps or both through letters simultaneously. Require local coverage of frequent symbols and remember whether any two emitted letters have differed. Reachability with parent pointers returns a pair of histories. For each successful case, the sets of symbols shown are already fixed. They are the frequent symbols plus any additional symbols from the specified endpoints. Consequently the number missed depends only on this case and equals the number of words in U violating these sets. Test that count once. This proves the polynomial bound, even though unrestricted exact distinct counting is hard in both Algebra R16 and F40. No low-degree or native performance guarantee.

## Largest guaranteed batch

Reduce from clique on a simple graph with n≥2 vertices. Take A=n+|E|+1 and one menu containing all the following binary words at one length. Use n vertex bits and n private blocks of length A. Unspecified bits are zero.

* Each vertex i gets A representatives. Each sets its vertex bit and all but one bit of its block, omitting a different position per representative.
* Each vertex gets one witness setting its vertex bit and its whole block.
* Each edge gets one witness setting just its two vertex bits.

Set k=number of words minus one. Safety means a third word lies in the hull. Two different representatives of one vertex enclose its full-block witness. Two representatives from different vertices enclose the corresponding edge witness exactly for edges. No other representative fits, since all its set bits must be in their union. Neither full block fits. Thus the representative graph replaces each vertex with a clique of A twins. Fewer than A witnesses exist. Dividing maximum safe size by A and rounding down gives the original clique number. The explicit-list decision problem is in NP by checking pairs. The reduction preserves the promised feasible k.

## Sharp wave obstruction

Suppose every nonempty unary restriction on a binary X with at least two words has a pair differing in all varying coordinates. Then ceil(k/2) waves suffice. Use one word in each of two frontier nodes if possible. Otherwise a single node holds every remaining leaf, so the stated pair works whenever at least two remain. Sublattices under coordinatewise order, even with fixed flips, have this property by minima and maxima. The hereditary condition is stronger than necessary. Sol's X={1000,0100,0010,0111} admits an initial complementary pair and meets the wave bound for all k, yet its last-bit-zero slice has no such pair.

In contrast let X consist of u one-hot words and k=u−1. Whenever there are r+1 unresolved points for r leaves, every pair could be merged, since no third word lies in the hull. After a singleton probe isolate that point with its own coordinate and continue on the remainder until one leaf is left. This forces k waves, which suffice by the ordered sibling strategy. The same holds for every 1≤k<u. Zero padding adds no information. Realize the language by a singleton 1 flanked on each side by u−1 menus {0,00}. Demand exactly u−1 long choices by total length. The one can occupy u consecutive positions. Thus the obstruction holds on balanced menus with interval lengths. An ordered bottleneck computation can give all reachable siblings of a trace but the next wave may still have only one safe call.

## Checks

All 255 nonempty three-bit languages, 1792 pairs and recursively generated coordinate partitions matched the merge thresholds. All 74 labeled graphs of orders two through four matched the representative criterion on 33605 pairs. Checked one-hot constructions through eight positions. A separate minimax program enumerated compatible residual frontiers and safe batches on six small systems. The five-point star takes 1,2,3,4,1 waves for k from one to five. The five-point inclusion chain takes 1,1,2,2,1. Aggregate 65104 charges including reserve under 190000.

Replay python3.13 -B verify.py then python3.13 -B waves.py from evidence directory. Manifest 73e9a87b736e84aa492de54924288dc4a07430950b866edf98c2a12a39f01d4d. Unchanged 19ff8a32db661be40164f4590a799b19a0685e03be405ec19b2848dc346935fd, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6 Python 3.13.12. Costs unknown. These tests cover finite geometry. The symbolic algorithm needs separate implementation and checks on ambiguous menus. No claim of an actual native trace partition.

