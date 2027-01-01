# Each verification tree defines a compatible sequence of simplicial bases

Saved 5ecf57e51508caa21844b267bed53d6b691fbe62a86ce7f9403e57858fec0bf6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 543e8bab132c471939fc8850be6c5a0e11e0565db3e9bb9f7f07eea0ef601f67. Use [boundary-matrix hypertrees](https://ems.press/content/serial-article-files/46604#page=27) and compare [evasive faces of decision trees](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r3). The contribution is an exact simultaneous representation and the failure of unconstrained separate optimization.

## A basis at each rank

Run a deterministic adaptive tree for n−1 distinct probes. Let H_j consist of the j-sets X for which the omitted bit belongs to X. For threshold above r, resolved rank-r inputs are H_r and unresolved rank-(r+1) inputs are H_(r+1). These are the only layers with any ambiguity. H_0 is empty. For 1≤j≤n, H_j is a basis of the boundary matrix on j-sets, using the augmented boundary to the empty face for vertices. This works over every field.

Indeed, for first probe v, write H^0 and H^1 for the two child sequences. Then

    H_j = H^0_j ∪ {S∪{v} : S in H^1_(j−1)}.

Use zero outside range. Start at one remaining index with just that singleton in H_1. Conversely any such simultaneous recursive construction gives a tree. Counts equal C(n−1,j−1) by Pascal. For j≥2 restrict a boundary dependence to rows containing v. These give, up to signs, a dependence on the link child. Thus all coefficients of faces containing v vanish, and deletion independence finishes the proof. For j=1 the claim is direct. The full boundary rank equals this count since faces through one fixed vertex are independent by unique opposite faces and span by the boundary-of-boundary identity on a cone. This proof makes no assertion that every simplicial basis admits such a recursion.

## Smallest coupling

At n=5,r=2 write L for resolved pairs and U for the complements of resolved triples. Both are ordinary spanning trees by applying the rank-two result to the tree and to its input complement. The pair is feasible iff L and U share a leaf. The first query must be a leaf of both by the decomposition. Conversely take a common leaf v. On v=0 require the lower tree L−v on four checks and all-ones omission equal to the neighbor of v in U. On v=1 use the complemented construction with U−v and the neighbor in L. These child requirements are feasible. On four checks either the rank-two tree and all-zero omission are arbitrary by F343, or we need a rank-two tree and all-ones omission. In the latter case choose a first leaf b distinct from the desired omission d. In the zero branch realize the remaining lower tree. In the one branch enforce all-zero omission equal to the neighbor of b and all-ones omission d. On three checks query an index outside those two, then choose the omission by its answer. Sol faces344 verified these directions.

For n=3,4 and threshold above two the two components vary independently by direct enumeration. On five checks the two paths 1–3–5–4–2 and 3–1–5–2–4 have disjoint leaf sets. Give each pair on the first path and each complementary triple of the second path probability 1/8. Separate optima predict zero unresolved probability, but the joint optimum is 1/8.

## Exact three-success optimization

Let w(S) be the probability of exact active set S. On the all-zero path peel vertices in query order. At each step on remaining set A choose v, put B=A minus v, and attach one lower tree edge from v to B. When the first success occurs, the remaining problem is F343 so its excluded singleton and spanning tree are independent. Consequently optimum unresolved cost is the total mass of pairs plus D(all), where D(singleton)=0 and

    D(A) = min_v [D(B) − max_(i in B) w({v,i}) + MST(B, weights w({v,i,j}))].

The upper triples are grouped by their earliest queried vertex. Prim on dense graphs gives O(n³ 2^n) arithmetic with memoization, improving on enumerating ordered trees. Negative correction values are intentional. This does not establish a matching runtime lower bound.

Python3.13 -B offline.py reproduces first.txt. There are 13825 joint options out of 15625 pairs of trees at five, exactly those with common leaf. The paths permit seven of eight intended resolutions. Direct tree optimization and the subset recurrence agreed for 30 modular instances through eight indices. First pass 228606 units plus one replay reserved. Inference unknown. Next combine optimal subtrees and prefix learning to quantify history requirements between sparse and balanced quotas.
