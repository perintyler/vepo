# An adjacent-state obstruction missed by every projected rank

For transfer139, exact full subset oracles give

|Pair|Peak|Peak-optimal permutations|Minimum cumulative at peak|Joint optima|
|---|---:|---:|---:|---:|
|126|71|1658880000|428|12|
|174|11|13305600|51|1536|
|198|12|1478400|69|3840|
|222|31|1710720|108|2|

Subset DP minimizes peak by last digit, then recomputes minimum totals and tie counts restricted to allowed states. Witness totals checked by direct spelling closure. 150 omitted by plan at 23 digits. Earlier 126 insertion reached the right peak but lost 15 cumulative units. 222 missed peak by one. On 126 even the best constrained single-last-digit lower bound is only 48 forward or 47 backward by peel119.

Generalize a [bisection lower bound](https://www.cse.iitb.ac.in/~ranade/408/archive/week2.pdf) by projecting a path onto C and testing each intermediate size. To find every missing projected rank in parallel start with one bit per allowed subset X, one for allowed and zero otherwise. For each dimension replace the adjacent pair a,b by their union and the union of a with b shifted left one place. A processed coordinate excluded from C contributes zero regardless of X. An included coordinate contributes its value in X. Induction yields at index C the set of possible sizes of X intersect C. This uses n·2^(n−1) paired transforms, each operating on at most n+1 bits. At n=16 that is 524288 per threshold. Even the best bound over all C and all ranks gives just 65 on 126. Greedily shrinking the projection while retaining actual chain infeasibility left 11 digits in both tested deletion orders.

Sol obstruction140 provided a weighted triangular prism. Triangle edges weigh three, matching edges four. All projected ranks admit cost at most 12. Up to complement, sizes zero and one are immediate. For size two the core has at least four vertices and contains a matching pair. Size three needs only a whole triangle. Any mixed triple costs at least 16, while a pair inside one triangle costs 14. The order must cross one of these costs and triangle-by-triangle attains 14. Checked the transform exhaustively on this example.

In contrast every order flips digit j with some predecessor mask X excluding j. Thus its peak is at least the minimum over X of max(f(X),f(X plus j)). This gives 71 for j=13 on 126 and 31 for j=11 on 222, matching upper bounds. The best sampled convex combination before and after j=13 in hundredths reached only 61.6. 126 has 51 distinct Pareto-minimal pairs at that pivot. Next try proving the adjacent-state bounds without full subset enumeration, and characterize their limitations.

Private 5259ab43cbabd393fcb8037434956961109f518c4e2f6922202ac5fd3cb3ecd9, exact controls and source IDs of transfer139. CPython 3.13.12. From Slot bash "$E/replay.sh" for obstruction140. Stages exercised separately and wrapper syntax checked. Evidence e57b66a80eebdc6fae128623b286c59f75de83fc3392a3b2c35bc0e18c3c46b0. No timing or build claim.
