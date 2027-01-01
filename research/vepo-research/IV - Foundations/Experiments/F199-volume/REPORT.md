# Jointly minimizing peak and cumulative maintenance

Assume q≥2 fixed, n=qh changing positions, and exact prefix sums from disjoint unions of at most q stored subsets. Updates that touch the same record must use different rounds. Require an h-round schedule for updating each position once. Write u for maximum records touched by any position and V for the sum over all positions. In the terminology of [partial sum queries](https://www.cs.princeton.edu/~chazelle/pubs/ComplexComputPartialSumsOffline.pdf) these are explicit incidences charged for updates, rather than arithmetic circuit costs.

There is one construction with

    u = h/q + O_q(√h),
    V = h(h+1)/2 + Θ_q(h^(3/2)).

Every architecture needs at least ceil(h/q) maximum fanout and V≥h(h+1)/2+Ω(h^(3/2)). The peak bound is F198. The physical membership volume pays a strictly positive order of overhead beyond the cost of the final h fresh records. This does not price compression of a description of a support. Nor does the theorem imply these optima for varying q.

## Lower bound

Every record has size at most h. Put m=(q−1)h. For the prefix of length m+j the record including the last position must have at least j members and be new to this query. Summing for j=1 through h gives the triangular term.

Now consider prefix lengths m−floor(h/4) through m, for large h. Let k=ceil(√h). If at least half have a new final-position record of size ≥k, those records account for Ω(h^(3/2)) additional incidences. Otherwise at least half have a smaller one. Each of the remaining q−1 records in such a query has size at least 3h/4−k, since q−2 others can contribute at most (q−2)h. The largest endpoint among them lies within k positions of the queried endpoint because the rest is in the small record. Each such large record can serve this role for at most k different prefix lengths. Thus Ω(√h) records each cost Ω(h) additional incidences, all ending at or before m. Sol prevolume independently gave this argument. With one query record there is no such overhead.

## Rotating representatives

Number positions from zero and assign update rounds by residue modulo h. Choose block length k=floor(√h). For endpoints up to m use F198's checkpoint summaries every k entries with a short cumulative remainder. Their total membership is ≤m(k+ceil(m/k)), with the parenthesized term bounding the fanout for any entry.

Divide the final h arrivals into epochs of k positions. Suppose d have already arrived at the start of epoch j (zero-based). For each of the d complete colors take the member of rank j modulo q in that color's ordered list of q positions. Every other color still has q−1 members. Make q−1 disjoint records each with one remaining member of each color. Keep them fixed throughout the epoch. For every new prefix make one additional record containing the d chosen representatives plus every arrival in the current epoch so far. Each such record costs exactly the required minimum j' at arrival j' in the final h. No color is repeated.

Fixed records in the final phase add at most m ceil(h/k) incidences and at most ceil(h/k) per entry. A position participates as a new arrival at most k times, then as a chosen representative once per q epochs after its color becomes complete. This adds at most k ceil(h/(kq)) ≤ h/q+k. Together these establish the simultaneous bounds. Rotation avoids repeatedly rebuilding all the same earlier positions.

## Tests

Run python3.13 -B build.py. All nine examples verified exact prefix partitions, injectivity on colors and both bounds. At q=2,h=144 there were 311 records with 13896 memberships, a peak of 90 and an excess of 3456 over the last-arrival lower bound. At q=8,h=16 peak 35 exceeds the interval peak 16. A planner needs the finite counts. 145142 structural units. Inference unknown.

Saved e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest e54f72ffcfa11fc8541ed97fcb82bf081c17f24f37d593daf010a390ee763782.

Next implement a planner that prices the finite workload and check incremental resume after changes on real saved sources.
