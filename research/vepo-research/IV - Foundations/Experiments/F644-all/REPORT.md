# Minimum comparison density for arbitrary fixed change limits

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence f3fa57ecce9a70090f7d7cc4617cd61375770cea761851175c8e1aae194ed362.

For every fixed r≥1 and D≥2 the least number of comparison masks required in a fixed design to recover all changes on n ordered snapshots is

    n (k+1−1/B)/2 + O_{k,r}(1),  k=2D+1,
    B = sum_{i=0}^s k^i                  if r=2s+1,
    B = sum_{i=0}^{s−1} k^i + k^s/(k+1) if r=2s.

There is at least one binary label, each changes at most r times, and at most D observed pairs at each vertex may have arbitrary mask errors. The additive term may be enormous. This is a fixed-parameter mathematical result. F639 precludes simply including D=1. The law unites F637–643. It differs from conventional [girth bounds](https://web.math.princeton.edu/~nalon/PDFS/ahl1.pdf) since short cycles can be present and either side of a cut may supply evidence.

F638 gives the local formulation and interleaving construction. F641's finite graph with root separation and girth >r works for all r because it forces an internal witness, and can be replicated with bounded rounding overhead. The lower bounds through r=k are F641–642. Here is the remaining lower bound, r>k. All graphs considered have the small-set property of F638.

## Growing from low-degree roots

Write roots for degree-k vertices, ordinary for degrees k and k+1, high for degree k+j with j≥2. Mark an ordinary vertex whenever adjacent to a high one. F643 says ordinary cycles and paths between distinct roots on at most r vertices require at least k marks. In the path case with k=5 and the only five possible marks the two endpoints, their neighbors and an internal junction, the junction has a neighbor of degree ≥8.

Start a formal k-ary tree at every root. It has unit mass at every position down to depth floor((r−1)/2), called full positions. If r is even add k terminal children of mass 1/(k+1) to each last full position. Total mass per root is B. The missing branch mass at depth i is at most B/k^i since all branches at that depth are identical and disjoint within the formal tree.

Map children to neighbors, excluding the edge to the parent. Prune the whole branch before counting a high vertex. Also prune a marked ordinary vertex at a full position of depth at least two. For a fractional terminal arrival count any ordinary vertex, even if marked. Thus kept full paths can be marked only at depth zero and one.

Kept full positions map injectively. A first repeat along a nonbacktracking path gives a cycle. Reaching a root at positive depth gives a cycle or a path between roots. For different branches from the same tree consider the two routes from divergence to first reunion, and for distinct trees take the two paths to first intersection. Each forbidden shape has at most twice the full radius plus one vertices, hence at most r, and at most four marks. This contradicts F643. In particular there are k choices at each internal expansion, as every kept nonroot has degree k+1. The same argument excludes a pruned marked arrival at an already kept position. Its endpoint if marked would be a root or at depth one there, giving at most four marks in total.

An ordinary fractional arrival cannot hit a kept full vertex either. The sum of depths is at most r−1 and any endpoint mark is already among the full path's first two marks. Two fractional arrivals may meet. The path could have r+1 vertices, so no exclusion follows. Instead their predecessors are distinct by full injectivity and the graph is simple. At most k+1 arrivals together spend at most one unit at the vertex. This includes fractional arrivals at ordinary vertices where missing full branches were pruned.

## Paying for pruned branches

Send the cost of hitting a high vertex directly to the incidence at that vertex used to reach it. A root predecessor costs at most B/k and any other predecessor at most B/k².

Group the full branches pruned at each marked ordinary vertex v. If only one, charge at most B/k² to any adjacent high vertex along the edge from v. If several, two from the same root would give an ordinary cycle with at most four marks. From different roots the paths meet only at v by injectivity. Their union has at most r vertices and at most five marks, so k=5 and v has a neighbor of degree at least eight by F643. Charge all these branches to one such incidence. There are at most k branches because each predecessor is distinct and v already has a high neighbor. Their total charge is at most B/k. Direct and grouped charges cannot share an incidence since the former has a kept predecessor and the latter a pruned position.

Each high vertex of degree k+j, j≥3, pays at most (k+j)B/k≤(j−1)B. At degree k+2 there is no multiple-branch charge and at most two root neighbors. Otherwise three roots and this vertex form a four-element set with no witness. The total is at most 2B/k+kB/k²≤B.

If there are L roots, LB is therefore at most n plus B times the sum of j−1 over high vertices. Rearranging gives total degree at least n(k+1−1/B). This completes the proof.

## Challenges

Sol independently checked the charging and flagged the two-terminal issue. Python3.13.12 -B -P offline.py. A 30-vertex example at k=5,r=6 has two roots at distance six meeting a marked terminal with only one high neighbor of degree seven. An eleven-clique supplies enough external degree to preclude any forbidden small set touching it, and its pendant ordinary vertices or the degree-seven attachment similarly cannot belong to such a set avoiding the clique. Directly checked all remaining small path subsets. Also checked 124740 scalar charge bounds with exact fractions over k=5,7,...,21, thirty r values per k and 2≤j≤20. 416500 units inclusive. Inference unknown. Next investigate consequences for verification parallelism and the still exceptional case of a single local error.
