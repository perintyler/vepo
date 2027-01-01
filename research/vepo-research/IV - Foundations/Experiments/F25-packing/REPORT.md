# A hole in the capacity region

Can one compute a verification budget from a rank function on requested groups? Even **all linear inequalities together** can fail for integer workloads. An exact planner now returns legal transcripts or rejects the deadline.

Use groups of sizes k_i≥2. In a damaged group exactly one path remains readable. Any one group can suffer this loss, with any survivor. Also allow no damage. Unrestricted calls give arbitrary stable named labels or one anonymous erasure on any missing path. Require full retrieval and identification. No native execution assumption.

## Equivalent leaf problem

First identify only the possible damaged states. Fix all labels to zero. In the binary decision tree assign one color per group and one leaf per possible local survivor. Whenever a color splits between children, its success child receives exactly one of its leaves. A successful request touching that group must specify the survivor alone. Conversely at any prefix a group entirely on the success side can be omitted, one entirely on the erasure side queried in full, and a split group queried at its designated survivor. The actual probe can be the complement of the union of losses in the success child. Padding leaves to equal depth is possible by assigning any suffix to a single known candidate.

For payload retrieval including absence, add exactly one call. A shared prefix for two damaged states leaves each missing a label dead in the other. A last call cannot separate them with both obligations satisfied. Thus any retrieval tree truncated before its last call identifies damage. Conversely omit nonsplitting nodes in the damage tree and use the maximal safe probes above. After any failure absence is impossible, so one final request suffices to collect the remaining live labels. On all successes the final actual split collects everything outside the final candidate loss. Query that loss set to distinguish absence and fill in its labels if available. At least two damaged states are required here.

## Two failed reductions

Define R(t,j) as the maximum number of leaves in a depth t tree with at most j colors. R(0,j)=[j>0]. At depth t>0 write H=2^(t−1). Then

    R(t,j) = max over 0≤i≤min(j,H) of
             R(t−1,i) + min(H, i+R(t−1,j−i)).

Put i colors in the erasure subtree. They can add at most i singletons to success, and other colors live only in success. Conversely take separate attaining subtrees and insert that many singletons into empty success slots as space permits. For i≤H one can ensure i colors actually occur in the erasure subtree by splitting color classes into fresh names.

At depth five the increments of R are 6,5,5,5,4,4,2,1. The workload (6,5,5,5,4) fits. For an explicit root split put 5,4 wholly on success and peel the other three into singletons there, leaving (5,4,4) on erasure. At depth four (5,4,4) fits by peeling 5,4, leaving (4,3) at depth three and putting the remaining 4 with two singletons on success. At depth three (4,3) fits by peeling the 4 and placing 3 wholly on success. Both children then fit a size-three group in depth two, plus a singleton where needed. Singletons can occupy any unused leaves. This also accommodates the other root child by subdivision.

**The balanced vector (5,5,5,5,5) fails.** At the root at most one size-five group can go wholly to success, since R(4,2)=9. At least four groups would retain at least four leaves each on erasure. But R(4,4)=15. This disproves smoothing, which would transfer one unit from the six to the four. It puts the infeasible integer point inside the segment between two permutations of the feasible vector. Hence no convex criterion on counts alone, including all weighted rank inequalities, suffices. Compare the integer points of [discrete polymatroids](https://arxiv.org/pdf/math/0307236). The obstruction does not exclude auxiliary integer variables.

One might also bound the number of groups of size at least k by U(t,k), with U(t,1)=2^t, U(0,k>1)=0 and

    U(t,k)=min(floor(2^t/k), U(t−1,k)+U(t−1,k−1)).

Indeed every touched group retains at least k−1 candidates on erasure, every untouched group k on success. Restrict to k candidates in counted groups first. This bound detects the first example.

**Even both tests together fail.** At depth six take five sixes and six fives. U(6,6)=5 and U(6,5)=12. The increments of R at six are 7,6,6,6,6,5,5,5,5,5,4,3,1. All prefix inequalities and all size thresholds hold. At most four whole groups fit in the success child by U(5,5)=4, with at most one six by U(5,6)=1. Thus on erasure there are at least seven groups, at least four of them retaining ≥5 leaves, each of the others retaining ≥4. The seven largest require at least 32 leaves but R(5,7)=31. This proves the obstruction. It remains open here whether the rectangular U bound alone is always attained for equal group sizes.

## Implementation and controls

research/foundations/packing.py enumerates splits recursively with symmetry reduction for equal sizes and memoized sorted child profiles. Singletons dropped from each search fit in arbitrary unused slots by the total size check. acquire executes the resulting calls against a supplied abstract probe with a count limit. The search may be exponential and is intended for small portfolios. These statements count calls only. Native per-target suppression, named object failures, unstable providers and externally linked labels require separate contracts.

Fresh Sol leaf_exchange independently derived R and offered a depth-six obstruction. Its first candidate actually fits, as shown by the explicit 64-leaf code in measure.txt and direct check in oracle.txt. Its later example also fails smoothing. The lead's distinct smaller example and stronger combined obstruction are above. The first nearby-size model incorrectly applied a bound across two regimes. The initial strong script omitted the limit of one six on the success child. Both failures and corrections are preserved. The rectangular local relaxation checks do not certify a complete schedule.

Python 3.13.12, clean CLI/MCP 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Parent b9d9f38042b039dbc5c89aa52d6ac6b9847d3640232db50ed20cf57545c82265, saved 2235bca347f8fdb5b4dcd1f1deb4d152344249af635a35c3f3381abe32dbef76. EVIDENCE.sha256 digest 3219edfdb3de0e7e7ee95edd9d9cfd5a61e94d4c7849fbb272b3eb4b7f059bf1. From evidence use python3.13 -B ranks.py, second.py, repaired.py and independent.py separately. Independent search enumerates 6561 assignments of two colors or unused at depth three and tests all 64 positive size pairs. All agree. Aggregate bounded by 218668 including reserves against 220000. See dated amendments for accounting. Scoped configured check passed formatting with host lock advisory. No Rust tests selected. Native syntax and 30 direct Python tests passed. No model price or timing claim.

Does taking multiple independent copies with a shared deadline fill these holes, or is a nonconvex obstruction extensive?

