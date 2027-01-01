# Every available disjoint split can still leave linear verification work

For infinitely many m there are O(m) available subsets of m compatible edits, including all singletons and the whole set. Ground baseline and singleton values at zero and grand value at one. Every other available value is an arbitrary rational, read on request. Every disjoint nonempty pair of available teams with available union is legal. Find a fully measured nonadditive split. A witness is guaranteed, yet deterministic worst case costs Θ(m) extra readings even with unlimited feedback. Extra masks or assumptions of bounded interaction order change the question.

## Construction

Take a simple cubic bipartite graph G with k rows and k columns. Each edge is a cell of four distinct edit sites indexed by layer 0 through 3. Hence m=12k. Use exactly the masks of all nodes in the following full binary trees, identifying equal masks.

1. Split the universe into rows by a binary tree, then each row into its three cells by a binary tree.
2. Within each column merge its three cells into their union by a binary tree.
3. Split each column union into the two layer halves {0,1} and {2,3}, then into individual layers, then split each layer's three sites by a binary tree.

There are 30k−1 distinct masks. The first tree contributes 6k−1, merges add 2k and the last stage adds 22k. There are 16k−1 intended equations and 18k−2 unknowns.

## Completeness of the split list

A parent made from whole cells with a whole-cell child has two whole-cell children. Otherwise both children must be partial column sets. To cover even one entire cell requires both to contain two of its sites, so they are the complementary halves of that column and give the intended column split.

Suppose all three masks are whole-cell sets. For a parent consisting of several full rows, a child made of full rows leaves a complement of full rows. Such a partition is a sibling split by laminarity. If neither child is of that form, each is confined to one row or one column. Two columns miss at least one cell per row. A partial row leaves another complete row impossible to cover with the other child. Within one row or one column the opposite family can contribute at most a single cell by simplicity. Only tree splits remain. Parents containing no full cell belong to disjoint laminar column trees below their roots and again only siblings qualify.

## Conservation and cost

Use parent minus children for stages 1 and 3, reversing the sign for stage 2. Every unknown mask appears twice with opposite signs. Form H with equations as vertices and unknown masks as edges. H is connected and the total known discrepancy is one. F71 applies. Mark the top equation of each three-cell row and column tree. Each G edge has a path between its marks using the cell edge and at most one further internal edge at each end. Every H edge is used by at most two paths, as at most two cells share that internal edge.

Use G with |∂S|≥h|S| for |S|≤k and h>0 constant. Such simple graphs exist by [Marcus, Spielman and Srivastava](https://arxiv.org/pdf/1304.4132) using successive bipartite 2-lifts starting from K₃,₃. Indeed the Laplacian Rayleigh bound on a centered indicator gives |∂S|≥(3−2√2)|S|(1−|S|/(2k)), so h=(3−2√2)/2 suffices.

After q readings at most 2q original paths break. If every component of the surviving G has size at most k, summing the expansion bound over components requires at least hk broken edges. Hence for q<hk/2 there is a unique H component containing more than k marks. Its complement has at most 2q/h marks, by applying expansion to the union outside the giant G component. Successive majority components are nested. Keep the discrepancy inside the next majority component by routing it through unread edges of the current one before replying. This preserves prior answers. All fully measured equations still hold, and every realized transcript has a completion. Reading all unknowns suffices by cancellation. This transfers the [Tseitin conservation obstruction](https://www.cs.toronto.edu/~toni/Papers/tseitin.pdf) to actual disjoint set unions through a linear-size family with no unintended equations. No general priority claim.

For comparison a balanced binary hierarchy alone takes O(log m) reads, measuring both child totals and following a nonzero child if the current equation holds. This concerns the search order of readings. A prescribed prefix interaction need not even be available.

## Evidence

Sol cell_challenge independently classified splits and used nested majority components with congestion at most three. The chosen marks sharpen that to two. Python 3.13.12, python3.13 -B verify.py. Five cubic circulant instances with 36 to 84 sites, five balanced controls. Exhaustive mask pair comparison, incidence check, embedded paths and exact small-side expansion. All counts matched, maximum congestion two. These finite graphs test the reduction only. Infinite expansion uses the cited existence theorem. Charged 126214 structural cases under 130000 plus unused 55000 reserve. Manifest d70024e3815c2b623766cbb2a46028c4edf3800d3cc80df1cd8b7c93fd5cb443. No timing, source change or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 892dc615b001f893e6a7992b84385bfce26c6db97f27aae7d5a096b9b06c90ef, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can a randomized strategy beat the lower bound on fixed polynomially bounded integer inputs?
