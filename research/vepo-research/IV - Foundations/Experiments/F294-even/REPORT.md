# Sharp reusable state counts and the geometry of equality

For finite nonempty downward-closed compatibility K, let M(X,Y) indicate X∪Y∈K. Allow all local subsets and all continuation subsets. For real rank r, the largest possible number of distinct rows over all proposal universes is

    2^floor((r−1)/2) + floor(r/2) + 1.

This holds at r=1 and all integers r≥3. Rank two does not occur. One independent summary needs exactly the ceiling of the binary logarithm of the row count in fixed-length bits. Equal rows remain equal under every common continuation, so the same count suffices for repeatedly merging such summaries. F292 realizes all these families in one fixed-width model by bundling observations. [Kotlov and Lovász](https://lovasz.web.elte.hu/morepapers/rsize.pdf) establish the exponential scale for general twin-free graphs. The proof below uses the extra intersection structure of the compatibility rows.

## Proof of the maximum

Use F293's signed trace argument, from [semilattice matrix factorization](https://users.math.msu.edu/users/bsagan/Papers/Old/gcd.pdf). With 1_K(X)=Σ_{S⊇X} a_S let p,q be positive and negative coefficient counts and f the number of maximal feasible sets, or facets. Then r=p+q, f≤p, Σa_S=1 and the number of states c satisfies

    c ≤ min(2^f, 2^q+p).

Each facet has coefficient one. With only one facet the indicator is a principal downset and r=1. With more than one facet at least one negative coefficient is necessary, proving the rank-two exclusion. The r=1 case attains two states by forbidding a single label.

For r=2k+1 the bound of F293 follows by splitting p≤k and q≤k. For r=2k≥4, if f<k the result follows immediately. Otherwise q≥k would force p=f=q=k. All positive coefficients would be one, incompatible with signed sum one. So q≤k−1. Since 2^q+r−q increases for positive integers q, the asserted bound follows. Sol even294 independently checked the latter argument and the example.

For either parity write h=floor((r−1)/2) and k=floor(r/2). Make a center facet of h labels and k more facets, each omitting one central label and adding a distinct private one. Use each omission at least once. The sum of the principal indicators of all facets minus the k principal indicators of center-leaf intersections is the desired indicator, since each leaf adds precisely its inputs containing its private label. There are k+1 positive and h distinct negative coefficients. The center's subsets give 2^h distinct facet records. The k leaves give k more singleton records. An infeasible set gives the empty record.

## Equality forces a common center

Assume r≥3. Equality requires q=h and p=k+1 by strict growth above. Every nonempty subset of the negative coordinates must occur as the negative part of some trace. All p possible singleton positive traces must occur as well, along with the empty trace. Thus every positive coordinate is a facet, since any nonfacet has a strictly larger supported superset. For each negative j let S_j be the positive part of the unique trace whose negative part is just j. Its size is one plus the absolute weight of j.

Intersections of traces are traces. Hence the positive part for any nonempty set of negatives contains each corresponding S_j, since intersection with the singleton-negative trace has that same singleton negative part. Distinct S_i and S_j meet in at most one facet by the empty-negative bound. They must meet because the trace for negatives i,j has size of its positive part exactly |S_i|+|S_j|−1. Its positive part is therefore precisely their union. If three sets meet pairwise but not at a common point, intersect the two traces for pairs i,j and i,l. Their positives include S_i and a further facet in S_j∩S_l, impossible for negative set {i}. All sets therefore share a common center, with the one-set case allowing any choice. Their other elements are disjoint groups. They exhaust all p facets by the total signed weight. Every nonempty negative subset has just the union of its corresponding positive groups with the center, again by total weight. The groups are singletons at odd rank. At even rank exactly one has two members and the others are singletons.

This classifies the state records up to renaming, allowing different ground proposals with the same record. Every individually feasible proposal has either a singleton leaf record or a record containing the center. If all pairs of proposals are feasible and any singleton leaf occurs then all records contain that leaf. Otherwise all contain the center. Thus all extremal families have conflict size at most two, including possible invalid singletons.

## Verification

Run python3.13 -B verify.py. Enumerate every nonempty downward family on five labels by facet antichains. The only ranks attaining the global formula there were 1,3,4,5,6. All equality cases tested have the indicated positive and negative incidence patterns. Larger constructions attained the formula through rank 15. 329142 units. Inference unknown. Saved 2eef28f6c6206be9aede28cad51eb77643ad6af7e5e7555d221ac8a783206793, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 67d2ac00420397d022001bdded8e7fbd305e05507268747350f8b70e1695fbe6.

Next quantify how a large minimal conflict reduces this extremum and whether the lost state capacity is exponential.
