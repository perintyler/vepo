# One advice bit substitutes for the last duplicate

Take the verified R15 Computation oracle, an unknown disjoint subcube partition of n bits with a stable arbitrary label per cell. Probing a point gives its exact labeled cell. To recover everything require exactly k calls when there are k cells. The scheduler may choose any batch size between waves. What does it gain from a hint about k before starting?

For a nonempty advice class S⊆{1,…,n+1}, promising only k∈S, the simultaneous optimal deterministic worst wave count at every such k is the number of iterations to reach k from j=0 of

    j ← j+1 if j+1 belongs to S, otherwise j ← j+2.

Thus no information can force k waves, while just **the parity of k suffices for ceil(k/2)**. The latter upper bound holds through k=2^n. No bound here on what computing the advice costs. If one duplicate is affordable, no bit is needed for this wave guarantee. Always issue two distinct probes as below when possible. The only potential duplicate is on the last remaining cell, leaving ≤k+1 calls. This last variant needs an observer accepting repeated replies, outside the strict prototype interface.

## Lower bound and pair construction

An adversary keeps a fresh cube of dimension n−j after j distinct cells, while any remain. It can complete the cube by a hidden chain of k−j cells for any still feasible larger count in S. If j+1 is possible only one probe is safe, since the whole remaining cube might be one cell. Otherwise at most two are safe. Any pair agreeing on a remaining coordinate can be put in one half, splitting the other half into the rest of the chain. Three points necessarily contain such a pair. Even for a fixed larger count the construction fits since k−j−1≤n−j. A one-probe answer peels the corresponding half unless only one cell remains. For an antipodal pair peel one half and the queried half of the opposite half, or both halves at the end. These replies maintain the invariant with the new j. Arbitrary labels preclude saving calls later to cover any duplicate. The update map is nondecreasing so slower early progress cannot improve the bound. Sol advice_pairs independently supplied the same invariant and monotonicity.

For the matching algorithm take any fresh point at a singleton step. At a double step consider the coordinate hull H of the remaining points R. If H=R, two antipodes cannot be in one proper subcube and at least two cells remain. Otherwise find any old cell meeting H. Its literals individually admit extensions in R, but the entire list does not. Binary search the first prefix with no extension. One point of R matching the preceding prefix and another matching just the last literal cannot share a cell. Their hull meets the excluded prefix. This noncube rule is safe even with no advice and can accelerate some instances.

## Implementation

In research/foundations/trace_pairs.py and TRACE_PAIRS.md, bit masks represent cells. For each coordinate compute covered mass conditional on 1 or 0. A fully covered side fixes the opposite bit in H. With d the maximum codimension, weights are exact multiples of 2^(−d) even after conditioning on a prefix. Use Computation R15's conditional-volume witness method to extend each prefix by taking the less covered side, updating weights only via literal incidences. The change here is constructing a pair from a forbidden conjunction and making the feedback cost explicit. At j seen cells of total S' literals the batch uses O(1+S'+j log(d+2)) integer and dictionary operations including disjointness checks. Masks may use n bits and volume numerators d+1 bits. No time comparison. For the broader advice model see [Böckenhauer et al.](https://doi.org/10.1016/j.ic.2017.03.001). No priority claim.

The API checks returned points, domain bounds, pairwise disjointness, advice consistency at termination and total volume. It still requires a truthful stable partition oracle. In particular the Director's R14 view-tree-scope report separates namespace validation, retained traversal and leaf reacquisition. A clean stored label cannot establish a new request's availability. This code never drops acquisition failures or treats unavailable observations as new cells.

## Evidence

All partitions up to three bits and all four-bit partitions through five cells, 856 total. All nonempty residual geometries through three bits, 274 total. Each produced a valid pair unless singleton, and no shared proper subcube. A six-cell chain on 100000 bits used 4 waves with no advice and 3 with parity or exact size. An 81-cell chain used 41 under each policy. An all-one target control with 13 cells required 13 unaided waves versus 7 with parity. Malformed and overlapping replies rejected. 30660 charges including reserve under 190000. Reproduce with python3.13 -B verify.py in the evidence folder. Manifest ccc98cd79fdcecba512fa91cfc1eea6f51fe350f317de8e4013f28b7471b655b.

Saved 19ff8a32db661be40164f4590a799b19a0685e03be405ec19b2848dc346935fd, parent 7e91f4ee34c074d57f009e387b5376fa4c246ae62143e6036ca4047f4d6a1bd3, Git base d6036f206787580a4b0f6d8548b43e1579589ecf clean 2bb27f6 Python 3.13.12. Configured scoped check ran formatting only. Saved syntax, 55 direct Python tests and documentation example passed. Costs unknown. Next ask how the advice versus redundant-call tradeoff scales for many simultaneous independent trace families.

