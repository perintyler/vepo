# Why two separated pairs do not cost a full product

Take four known chains with total size N and the prefix-set diagnostics of F272. In every allowed word each w consecutive positions meet every chain. For 1≤T≤N⁴ one can use O_w((N⁴/T) polylog N) simultaneous tests to leave at most O_w(N T^(7/8) polylog N) compatible prefix vectors. The design is deterministic by existence with unlimited local computation. Balancing the batches with T=N^(8/5) gives a two-batch upper exponent 12/5. This is for known chains.

Fix a true order and let G contain the reported edges. A candidate prefix p has cutoff t_i equal to the position in the true word of its last member on chain i, or zero. Its surviving alternative word respects every edge with span ≤w. When two cutoff times differ by g≫_w 1, **no recorded edge between these two chains** can have an endpoint between the cutoffs or up to εg outside, with ε=1/(100w²). Indeed in the interior, a label from the earlier-cut chain is after the alternative cut and one from the other chain is before. At least one is g/2−O(w) true positions deep on its side and thus Ω(g/w) places from the cut in the alternative by chain order. Near an endpoint a label on that endpoint's chain is within w(εg+2w+2) places of the alternative cut by density, while a label on the other chain is at least (g−εg−2w)/w−2 places away. These separations contradict span w for large g. The argument also covers zero cutoffs by density at the exterior.

Write the three successive gaps in decreasing size as c≥a≥b, replacing zero by one for counting. Use dyadic scales so log factors are immaterial. A query made by giving a group of chains the counts at a single true time cannot elicit an edge internal to that group. Also, if the selected times for two groups are between or just outside the relevant two cutoffs, the preceding observation bars their cross reply. If some tested group times are well separated, the query must fail by density. Thus such a query would exclude the candidate. This handles the cross replies raised by Sol tree274.

## Individual tests

One can hit any specified product of time intervals of lengths d_j on the groups at cost O_w(N⁴/∏d_j). Grid one representative chain of each group at stride of order d_j/w, and leave all other counts unrestricted. Use unit stride for small d_j. By density every such interval admits a representative count on its grid. Include every assignment of chains and dyadic widths whose product exceeds T up to constants, costing the stated budget.

* Splitting at the largest gap and taking times within its two separate interior thirds gives c²≲T.
* For four singletons use a small fixed fraction of the nearest cutoff gap as each time radius. This gives ca b²≲T when c is at an end, and a² b²≲T when c is in the middle. The tests are needed only when b exceeds a fixed constant.
* In all cases ca²≲T. When b is much smaller than a, merge the closest pair and repeat the three-group argument of F272, using widths of order c,a,a. Specifically each merged time is near a representative cutoff within a small fraction of its nearest exterior gap. The pair diameter fits within the remaining extension margin ε. If c is in the middle and much larger than a, the exterior gap of the merged pair is c, so this works even for b comparable to a. In the other cases with b comparable to a, the singleton inequalities already imply the result. For bounded a use c²≲T.

Here ≲ absorbs constants depending on w. Thus ca≲T^(3/4). At bounded b the count per scale is O_w(Nca). When c is at an end or comparable to a, the singleton bounds give cab≤√((ca)(cab²))≲T^(7/8).

## Collective test for a large middle gap

The remaining shape has two pairs of diameters about a and b separated by c much larger than both. Group the candidates at this scale into O_w(N/c) regions by putting the two pair locations into bins of size ηc for sufficiently small fixed η. Only constantly many second bins are possible per first bin. Use this argument for a,c with a/c sufficiently small relative to ε, absorbing other cases by comparability.

In a region, greedily pack disjoint squares of count vectors in the first two coordinates centered on surviving projections, of side a small constant times a. Pack the second pair similarly with side proportional to b. Let the numbers packed be U,V. Each square is made by independent count perturbations small enough to move the true times by less than the extension margin for its pair. At either boundary truncate inside the domain, retaining comparable lengths by chain density. The greedy packing covers all projections after constant enlargement.

The tested points must avoid the product of the two unions. A point in this product would have to fail by the large time separation. An internal reply is impossible by the recorded-edge exclusion for the packing center of that pair. A cross reply is impossible by the same exclusion for any survivor in the region, since both bins and both perturbations fit in the extended cross interval. This is where many different potential alternatives can be used in one argument.

Add O((N⁴/T) log N) uniform points chosen to hit every such product of volume greater than C T(U+V). This is a finite [rectangle hitting](https://www.wisdom.weizmann.ac.il/~naor/PAPERS/sketch.pdf) argument. Integer square families have at most N^O(U+V) specifications. Each product of the indicated volume is missed with probability at most N^(−Ω(C)(U+V)), so a suitable sample exists. Use all assignments of pair labels. Consequently UVa²b²≲T(U+V). Since U≲c/a and V≲c/b by the one-dimensional progression of cutoff centers, this bounds the number in the region by O_w(Tc/b). More explicitly, centers in one bin of length a for the first location of a pair have both coordinates within O(a), allowing only constantly many disjoint squares, and likewise for b. The elementary bound per region is O(c²ab). Over all regions use

    N min(cab,T/b) ≤ N √(caT) ≲ N T^(7/8).

Summing over dyadic scales completes the proof.

## Record

Python 3.13 -B certify.py and arcs.py here, seed 274. The first checks integral log-scale inequalities through exponent 36, numeric endpoint margins and all subset products of one sampled seven-by-seven incidence graph. At T exponent 32 the maximizing tested scales include (16,8,4) giving 28. The second counts 401 common-edge ideals on a 48-label pair and samples 60000 rank locations on planted 9600-label pairs with every common short arc recorded. These are checks of proof ingredients and do not evaluate optimal policies. Structural charges 249162+88561, inference unknown. Saved ac8746131a26c02041c151141d32c2e860443c0d5569ce7a5db33cce5e788293, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 3559b18d5e49d8ef05d1f1fadc485c11d429246ea2fed89a950a4bb4fc4a1d78.

Next replace the branching case analysis with a uniform coarsening argument. Reported edges between two ordered chains generate a monotone frontier, with many fewer descriptions after rounding to larger cells.
