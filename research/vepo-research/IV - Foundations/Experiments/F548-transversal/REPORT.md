# An exact page law via topological Hall

Saved 230c7ffb86c5c84fce38bbcc8a453c503adb2b5a73036101223f1d99826e9853, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence d93768a70ebfef5f0f34b98f570313a69b7514e5f1da619177117d1392b53c92.

There are d disjoint chains, lengths L_h, n indices in total, and one bit per side A,B per index. Flag any same-chain A_i=B_j=1 with i≥j. Store the bits once in arbitrary disjoint pages of capacity b. Every deterministic exact decision tree reading whole pages has worst cost at least

    ceil((n + ∑ min(b,L_h))/b).

When every length is a multiple of b this is exactly n/b+d. For the upper bound align pages by side within each chain, scan A from above until a mark, and inspect B through the highest A mark. Its two containing pages can both be needed. The lower bound also implies full inspection in the worst case when every length is b, even with free adaptive feedback and arbitrary mixing of chains. This extends F547.

## From a transversal to a computation lower bound

Use a graph with edges A_i B_j within each chain for i<j. The graph records incompatibility for choosing a monomial support. Every independent selection extends to an A suffix and B prefix sharing a threshold on each chain. Choose the threshold between the largest selected B and smallest selected A, with the endpoints of the chain as defaults. The extended support has a nonzero multilinear coefficient by the product-of-ORs restriction of F547. Thus the number of distinct pages touched by the selection lower-bounds decision tree depth.

## Homological obstruction

Use reduced homology over the two-element field. We recall the [topological Hall criterion](https://arxiv.org/pdf/2511.04863) with a short chain proof. If for every nonempty family I of colors the induced complex on those colors has vanishing reduced homology in degree |I|−2, then some face meets all colors. Starting with the empty face, inductively choose a chain c_I of dimension |I|−1 whose boundary is the sum of c for all one-color deletions. The required boundary is a cycle since each double deletion occurs twice. Vanishing allows it to be filled. Under the simplicial map to color labels the chain maps to the full simplex on I with coefficient one, by augmentation and induction on boundaries. Hence at least one face in the chain meets all colors.

Color every site by page. In the independence complex induced by any nonempty page family, within a chain the neighborhoods of vertices on the same side are nested. When N(u)⊆N(v), delete v by mapping it to u. Each face and its image have independent union, so this preserves homotopy type. Retain one vertex of minimum neighborhood on each present side. A chain contributes a contractible factor unless both sides occur and the induced graph is complete bipartite. Indeed an edge between the two retained vertices forces every cross edge. In the complete case the factor is a zero-sphere and the selected indices on opposite sides are disjoint, contributing at most L_h vertices in total.

Joins across chains therefore give either a contractible complex or a sphere of dimension m−1 for m contributing chains. In the latter case the total number of original bits in the family is at most bm+E, where E=∑max(0,L_h−b). This is the crucial capacity constraint. Sol supplied the folding and chain proof for L_h=b.

## Partial pages and deficiency

Suppose there are P nonempty pages. Put U=bP−2n for unused slots. A family of |I| pages holds at least b|I|−U bits. In the spherical case |I|≤m+D where D=floor((E+U)/b). Add D disjoint dummy cliques, each with one new vertex of every page color and no other edges. On any nonempty color family, each dummy factor is a nonempty discrete space. Joining the m-fold sphere with D such factors has no reduced homology below degree m+D−1, by iterating the union of cones on the previous complex (or the join formula). The contractible case stays contractible. Thus the Hall criterion applies, and deletion of the dummies loses at most D colors. This forces depth at least P−D=ceil((2n−E)/b), proving the claim.

## Check

Python3.13.12 -B offline.py reproduces first.txt. All 15400 partitions for two chains of three into pages of three have a monomial hitting all four pages. For a chain of six with the same page size, only 12 of 15400 layouts have maximum such support three. Also two pair-page controls. Presummed 711760 units inclusive. These counts measure monomial bounds. Individual layouts might require more reads. Inference unknown. Next determine whether the rounding loss can always be shared across unequal chain lengths.
