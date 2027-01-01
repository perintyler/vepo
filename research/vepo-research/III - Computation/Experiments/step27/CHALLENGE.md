# Independent challenge for step 27

The adjacent-length restriction preserves #P-completeness under a polynomial-time metric reduction. A three-query extraction gives the core construction, and a compact arrangement of marks yields a single-query extraction. No tests were run. Inference cost and charged operation counts are unknown.

## Extracting both endpoint shifts

Fix an explicit binary wildcard pattern of length P, with at least R wildcard positions at both ends. For a query r between 0 and R, use r prefix and r suffix menus with alternatives 0 and 00 and request total length P+3r. The pattern emits one bit per position. Combine each fixed run into the alternatives of the preceding wildcard menu, which exists because of the initial margin. Every menu now has two distinct nonempty words of equal or adjacent lengths.

The total length requires precisely r long padding choices. For each shift j in the interval [0,r], exactly j long prefix choices are feasible. Stripping the common r zeros at each end, the query counts the union of pattern copies at shifts 0 through r, with all positions outside each copy fixed to zero. Multiple padding choice vectors produce the same shifted language.

For a nonempty set of shifts with span s, all marked positions are in the common overlap by the margins. Conflicting marks make the intersection empty. If no marks coincide, the intersection size is 2^(P−s−kD), where k is the number of shifts and D the number of marks per pattern. The same count holds for each translate of a given subset, independently of r. A subset normalized to start at zero therefore contributes its signed intersection size r+1−s times when s≤r, and zero times otherwise. With Z(r) the distinct count, Z(R)−2Z(R−1)+Z(R−2) retains precisely the signed intersections of sets that contain both 0 and R.

## Which interior shifts survive

Given an n-vertex simple graph with n≥1, first choose distinct nonnegative integers b_i with all positive pairwise differences distinct and maximum at most U, where U≥1 is polynomial in n. Greedy selection as in round 13 gives such a list. Put a_i=10U+b_i, A={a_i}, and take the unscaled endpoint T=100U. Declare the following positive distances allowed:

- T, a_i and T−a_i for every vertex i.
- |a_i−a_j| for each distinct pair of nonadjacent vertices i,j.

Multiply all allowed distances and the endpoint T by h=2(n+1), and write R=hT. An interior shift compatible with both endpoints must be h times an element of A or T−A. Indeed, the small within-copy distances are at most U, and complements of those distances lie above every allowed interior distance. Distances from one copy to the other lie between 78U and 80U before scaling and are forbidden. Within either copy the unique positive differences give exactly the nonedge compatibility relation. Consequently the feasible subsets containing both endpoints correspond to the empty interior set or to a nonempty independent set in one of two reflected copies.

For every forbidden positive distance d≤R, place a zero mark and a one mark at distance d in a private region. Keep marks in distinct regions more than R apart. Add singleton zero marks in fresh regions until D is congruent to n+1 modulo h. Add the wildcard margins and round P up to a multiple of h. The explicit pattern has polynomial length. A pair of shifts has a mark conflict precisely when its distance is forbidden. If all distances in a set of shifts are allowed, no marks coincide, since every positive within-region mark distance is forbidden and every inter-region mark distance exceeds R.

## Recovering the count

For the retained subsets, P and their span R are multiples of h. Modulo M=2^(n+1)+1, each signed intersection size is therefore −1, since 2^(n+1) is congruent to −1 and D is congruent to n+1 modulo h. If K counts all independent sets of the input graph, the number of retained nonempty intersections is 2K−1. This lies between 1 and M−2, so the least nonnegative residue of −Z(R)+2Z(R−1)−Z(R−2) modulo M gives 2K−1 exactly. Recover K by adding one and dividing by two. Round 13 supplies the metric reduction to independent-set counting and the #P membership argument by guessing output bits once and checking attainable prefix lengths.

This construction isolates endpoint inclusions without forcing the individual padding choices to encode arbitrary shifts. Its surviving intersections include the endpoint-only set once and each nonempty independent set twice.

## Single-query metric reduction

Use the same unscaled allowed distances and endpoint T, now scaled by H=q² with q=10(T+n+2)² and R=TH. The endpoint argument still gives 2K−1 feasible subsets containing both endpoints. Every feasible subset has span divisible by H and size at most T+1, since all allowed differences are multiples of H.

Use compact private regions to forbid all nonmultiple distances without creating any coincident marks for allowed distances. The following coordinates are local to each region. For each k=1 through T, place zero marks at jq for j=1 through q and one marks at kH+t for t=1 through q−1. Their cross differences yield exactly the distances (k−1)H+lq+t with 0≤l≤q−1 and 1≤t≤q−1. In a separate region place a zero at 0 and ones at (k−1)H+jq for j=1 through q−1. This covers the other nonmultiples of H in the block. In each region all marks have distinct residues modulo H. The only cross-value distances in these regions are nonmultiples of H. For each forbidden multiple of H up to R, use one zero and one one at that distance in a fresh region. Keep marked positions in different regions more than R apart. Add isolated zero marks if necessary to reach D≥n+1. There are at most 3Tq+2T+n+1 marks, giving H>(T+1)D+T+2 for the chosen q. This is a polynomial-size explicit pattern. Give each end a wildcard margin of at least R.

Query Z(R) once. Set E=P−R−(T+1)D, which is nonnegative by the margins and the preceding inequality. Each nonzero inclusion-exclusion contribution has exponent P−s−kD≥E, where s is its span and k its size. If s<R, then R−s≥H, so after dividing by 2^E this contribution is a multiple of 2^H. The surviving terms with span R are exactly the sets containing both endpoints, each with normalized signed contribution

    (−1)^(k+1) 2^((T+1−k)D).

Their sum has absolute value below 2^(H−1), since there are at most 2^(T−1) such sets and each term has absolute value at most 2^((T+1)D). Recover their signed sum as the centered residue of Z(R)/2^E modulo 2^H. Reduce that sum modulo 2^D+1, where each term is congruent to (−1)^(T+2). After multiplying by this same sign, the least nonnegative residue is 2K−1 because 2K−1≤2^(n+1)−1<2^D+1. Adding one and dividing by two recovers K. All the postprocessing uses integers of polynomial bit length.
