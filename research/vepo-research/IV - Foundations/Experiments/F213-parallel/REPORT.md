# The residual work bound needs only degree-dependent depth

Given an arbitrary simple bipartite support on n+n vertices, m edges and maximum degree d, let the hidden object be a perfect matching in the support. Ask individual edge questions. The F212 guarantee of at most (m−n)/2 misses is achievable while directly observing all n hits, in at most

    (1+d+d²+d³)(2^d−1)

batches, independent of n. For d≤3 a fixed identification batch followed by confirmation suffices. At d=4 a fixed identification batch can exceed the miss budget. These are bounds for the stated envelope, not the generally smaller optimum of F211.

## Parallel scans

In each residual graph call a vertex eligible when no neighbor has smaller degree. Choose a maximal subset of eligible vertices at pairwise distance at least four. Query all incident edges of these vertices together. Remove them and their observed partners. No chosen pair of stars interacts through an edge between removed endpoints. If a chosen vertex of degree k matches a partner of degree l≥k, the k−1 misses are paid for by the drop (k+l−2)/2 of the residual potential. These drops add across stars.

Let C=1+d+d²+d³. At any moment a vertex of degree at most k still present will be removed in at most T(k)=C(2^k−1) further batches. This holds vacuously for k=0. While eligible, every time it survives a batch at least one vertex within original distance three is removed by maximality. There can be at most C such batches. At its first ineligible batch some neighbor has degree at most k−1. Within T(k−1) batches that neighbor is retired by induction. Our vertex either leaves too or now has degree at most k−1 and leaves within a further T(k−1) batches. The bound follows. Sol parallel_min independently obtained a size-independent bound by a priority coloring and a larger ball. The induction avoids raising d to a power of order d⁴. Polynomial dependence on d remains open here.

## Fixed identification through degree three

Remove edges in no perfect matching. This only reduces the budget. Work separately on connected components. Each has equally many vertices s on each side. A nontrivial component has minimum degree at least two and no bridge. Indeed any edge used by one perfect matching and omitted by another is on a cycle of their symmetric difference. If an edge occurs in every matching, it is an isolated pair after pruning.

With e edges ask the complement of a spanning tree. This is a [global forcing set](https://www.sciencedirect.com/science/article/pii/S0166218X2500335X), as any two distinct matchings differ along some cycle. For e≤3s−2, even if every question misses, e−2s+1≤(e−s)/2. At e=3s or 3s−1 we need one guaranteed hit among the questions. Construct a spanning tree admitting no perfect matching.

If regular choose any row v. Otherwise exactly one column has degree two. Among its two neighbors at least one row v has degree three. Remove v and its three neighbors. In the regular case each remaining component has a positive multiple of three edges to those removed columns, by comparing degree sums on both sides. There are six such edges total, so at most two components. In the other case there are five edges total, and absence of bridges implies at least two per remaining component. Again at most two. If two, each component must attach to at least two of the three removed columns. A single attaching column has at most two remaining incidences, and if both go to one component with no other attaching column, its edge to v is a bridge. Hence some removed column attaches to both components. If just one component, any attaching column works.

Return v and that one column. Take a spanning tree of the connected graph now present. Attach both other columns as leaves at v. This tree has no perfect matching as desired. Once the fixed batch distinguishes the matching, explicitly read any remaining hits together. In F211 add one prior mandatory batch and reject any impossible answers. One can test which edges lie in some perfect matching using a feasibility check with each candidate fixed.

For the complete four by four graph the unread edges of any fixed identifying set form a forest, since every cycle allows alternating extensions. At least nine of sixteen edges must therefore be read. If exactly nine are read, the seven remaining edges include two disjoint edges, extendible to a perfect matching. Hence some matching has at most two hits among the nine. If ten are read at least one hit can be placed outside. With eleven or more questions at most four hits are possible. Thus at least seven misses can be forced against a budget of six. This obstruction is sensitive to the miss metric. [Complete matching recovery](https://arxiv.org/abs/2507.03151) counts all entry queries.

## Checks

Run python3.13 -B check.py for exhaustive subcubic supports through side five up to row permutations. At size five the script constructs and tests identifying trees on 31295 feasible representatives, checking all matching answers. Run waves.py for exhaustive fixed identification at side four on complete support and seeded irregular and regular-maximum examples through side 128 and degree cap twelve. In those samples at most 26 parallel scans sufficed. These are structural counts only. 121226+69392 guarded candidate or phase states. Inference unknown.

Saved 83130c1b2ce38f1e545caccbaa0408715c72f8a213b2b232a7a4b7a8735146b8, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. Slot sync initially ran from the evidence directory and reported no active Slot. After confirming the ref log and mapping, sync from the assigned directory confirmed the same ID. EVIDENCE.sha256 digest 8bbe55d378c9bc97c3677a599d22439eb21adc9feb0dffab3817edd8de14a8f4.

Next develop a prospective scheduling algorithm for fallible witnesses, measuring their joint failure sets before spending queries.
