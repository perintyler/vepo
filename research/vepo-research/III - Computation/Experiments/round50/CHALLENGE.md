# Independent paper challenge

The model is exact acquisition of every partition product. A query reveals the entire product containing its vertex. Rounds may contain arbitrarily many simultaneous queries based on earlier replies. Claims below are elementary paper arguments.

## Exact acquisition and face coloring

The minimum worst-case number of rounds is the minimum number of ordered colors on the d-cube such that every face of dimension at most two has a unique minimum. On the all-singleton run, assign each vertex its query round. For any face F, replace its singleton cells by one cell F and retain the other singletons. The two runs agree before the first batch that meets F. That batch must contain exactly one vertex of F. Conversely, run the color classes in order and skip vertices of products already returned. The first batch meeting each product then queries it exactly once. The same argument works at any dimension bound. If algorithms randomize and the guarantee is sure for each tiling, there are only finitely many tilings with a common fixed label, so a single seed works on those tilings for the lower bound.

## A local lower bound

At a vertex of color higher than c, consider n incident directions whose neighbors have color c. Each vertex obtained by flipping two of those directions must have color lower than c. Otherwise that square has two minimum vertices. Regard the colors on these pair flips as edge colors on a complete graph of n directions. At each direction, the incident edges of color i count neighbors of color i at the original neighbor of color c. Consequently, if a_i bounds the size of any such group of color i, then n is at most 1 plus the sum of a_i for i below c. One consequence of this recurrence alone is the lower bound d ≤ 2^(k−1) − 1 for k rounds.

The following capacities strengthen the bound.

- a_1 = 1 and a_2 = 2 are valid by the recurrence.
- a_3 = 3 is valid. If there were four directions, the pair flips on them would have colors 1 and 2, and edges of color 1 would form a matching since a_1 = 1. Each triangle thus has at least two edges of color 2, which meet at a direction. The square based at the original single flip in that direction forces the triple flip to have color 1. Any two of those triple flips have distance two, contradicting the unique minimum on their square.
- For c greater than one, if 1 plus the sum of previous capacities is odd, equality is impossible. It would require every direction in the complete graph to attain each capacity and hence to have exactly one incident edge of color 1. A perfect matching requires even order.
- Thus one can use a_4 = 6, a_5 = 12, and subsequently double each capacity. The candidate from the sum before each of these steps is odd, and removing one gives the stated even capacity.

At a globally latest vertex, all d neighbors have lower colors, since edges must have distinct colors. Summing the capacities gives d at most 1, 3, 6 for k = 2, 3, 4, respectively. For k at least 5 it gives d ≤ 12 × 2^(k−5).

## An additive upper bound

Folded Hamming weight fails already in a square, where the colors by successive weights would be 1, 2, 1. The two opposite endpoints tie for the minimum. Ordinary Hamming weight is valid and uses d+1 colors.

Dimension three has a three-color construction. Color two opposite corners first, the remaining vertices of weight one second, and the remaining vertices of weight two third, measuring weight from one of the first corners. Edges have unequal colors and each square contains exactly one of the first corners. Partition the coordinates into floor(d/3) triples and any leftover single coordinates. Add the individual block colors, using colors 0 and 1 on single coordinates and shifting the triple colors down by one. Any cube face is a product of its projected faces, each with a unique minimizer in its block. Its unique minimizer for the sum is the product of those minimizers. This uses d+1−floor(d/3) colors and is exact for dimensions zero through four by the capacity lower bound and the constructions.

## Sharp total duplicate count with one or two rounds

Count one duplicate for every call beyond the first in a product. With one round all vertices must be queried, by the singleton instance. For d at least two the worst-case count is 3 × 2^(d−2), attained by a partition into parallel squares. For two rounds and d at least three the minimum worst-case count is 2^(d−2). Query one parity first and then all uncovered vertices. Edges incur zero duplicates, and squares each incur one. Two rounds suffice for zero duplicates when d is at most one. In dimension two the two-round optimum is one, by parity for the upper bound and the capacity bound for the lower bound.

For the two-round lower bound, fix the first-round set S. On any transcript the second round must query every vertex outside the products already revealed. Indeed, each such vertex could be a singleton on a consistent tiling. A face with s vertices in S therefore incurs s minus 1 duplicates for positive s, and its size minus 1 when s is zero.

In any three-dimensional block, there is a tiling with at least two duplicates. If both sides of the cut S have a monochromatic edge, use one edge on each side. If either side has a matching of two monochromatic edges, use those. In each case fill with singletons. Otherwise at most one side contains any monochromatic edge, and all such edges share a vertex, since a pairwise-intersecting family of edges in a triangle-free graph is a star. Delete its center, or any vertex in the absence of such edges. The 3-cube minus a vertex is connected, so the cut there agrees with parity up to exchanging sides. If the full cut is parity, tile the block by two parallel squares. If the exceptional vertex was added to S relative to parity, any square through it has three hits and incurs two duplicates. If it was removed, use an untouched edge incident to it and the parallel square opposite a square containing that edge. The opposite square has two hits. Tile the full cube by disjoint parallel 3-cubes and apply this argument in each block. Product responses in other blocks cannot waive any second-round requirement.

The block argument also gives a general lower bound for more rounds. Suppose a q-cube needs more than R rounds for exact acquisition, and d is at least q. In each of the 2^(d−q) parallel q-dimensional blocks, answer with singleton cells until a batch contains two vertices in a previously untouched face of dimension at most two. Then reveal that face as one cell, and use singletons elsewhere in the block. All answers in that block up to this event are consistent with the chosen face, and subsequent replies can preserve the tiling. If a block reaches completion without such an event, first query rounds in that block give an R-color unique-minimum coloring of its faces, contradicting the premise. Hence at least one duplicate is forced in every block, even when choices in one block depend on replies from other blocks. This argument also permits repeated singleton calls, since they only increase the total.

For a per-product cap instead, the singleton reduction works with unique minimum replaced by minimum multiplicity at most the allowed calls per product. A cap of two or three gives a two-round optimum for d at least two by parity and the single-square lower bound for one round. A cap of four gives one round. These statements assume every product must be acquired. An output convention requiring only a known label can admit earlier stopping when no unseen product boundary must be certified. Arbitrary unknown labels still force singleton queries if labels must be correct at all vertices, and a guarantee against duplicate calls still applies to an indistinguishable tiling through its first affected batch.

## Cost and limits

One independent paper review. Inference unknown. Zero model executions, builds, benchmarks, network calls, or paid compute. This establishes bounds and a sharp two-round duplicate count, with the exact-round problem in general dimension still open in this review.
