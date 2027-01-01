# The cost of crossing failure footprints

After verified Round 7 (manifest 05045ac33fe17bb3343ebd600ebda6d5dbd310e83aae297bdaf0b34be0c45744). In each of g≥1 groups of d≥2 paths, path i requires every local object except i. One persistent object loss anywhere or none. A damaged group retains just one live path. A call requests any subset. It returns all corresponding arbitrary stable named labels if all requested paths are live, or one anonymous erasure otherwise. Require every live label and the loss state. No prior, retries with new data, or native failure assumption. Group means a set of paths exposed to different local failures, unlike the disjoint loss units in the released Possibility result. A provider returning named failures can behave differently.

**Result.** Compute a table

    U(t,1) = 2^t
    U(0,k) = 0 for k>1
    U(t,k) = min(floor(2^t/k), U(t−1,k) + U(t−1,k−1)) for t≥1, k≥2.

Let T be the least t with U(t,d)≥g. The optimal adaptive call count is **T+1 or T+2**. A compiler achieves the latter. When g=floor(2^d/d) as d grows the optimum is (c+o(1))d, with c in (1,2) solving c H₂(1/c)=1, H₂ binary entropy. A fixed schedule needs (2+o(1))d. For d=128 the intervals are 165–166 adaptive and 252–253 fixed. Those are arithmetic bounds on huge instances, not the size of a replayed fixture.

## An exact acquisition shift for antichains

Suppose there are at least two distinct nonempty possible loss sets, pairwise incomparable under inclusion. For unrestricted calls and independent arbitrary labels the exact adaptive cost with possible absence is **one plus the cost of identifying just the nonempty loss sets**, ignoring labels. This applies beyond the specific construction.

For necessity fix labels to zero. After any transcript consistent with two damaged worlds, each has a live path dead in the other, so both still lack a required label. A last call cannot resolve them. Any erasure misses the obligation in that world, and two successes cannot distinguish the worlds. Truncating the last call must therefore identify the damaged worlds.

For sufficiency take a reduced identification tree on the damaged worlds, removing nonsplitting queries. Enlarge each query to include every path outside the union of loss sets on its success branch. It preserves each answer and acquires everything safe on that branch. After an erasure, absence is excluded and one final call on all live paths suffices once identified. On the all-success branch the final split into a single damaged world already acquired every path live in that world. Query its possibly lost paths together, obtaining either all remaining labels under absence or the diagnosis by erasure. Sol capacity_tree contributed this upper argument. With nested losses the truncation proof fails. With one proper loss set the identification cost ignoring absence is zero but two calls can be necessary.

## Multiplexing a forced sequence of erasures

A group with k possible survivors responds on all k states with success if omitted, and erasure if two group paths are queried. A local singleton probe can send exactly one survivor to success, leaving k−1 on erasure. Consequently each group with unresolved alternatives has a canonical branch following erasure whenever possible. Resolving it needs at least d−1 erasures. The g distinct padded canonical leaves in a t-call identification tree give

    g ≤ sum_{j≥d−1} binom(t,j).

This refutes the prediction that max(d,ceil(log₂(gd+1))) plus a constant suffices. At g=floor(2^d/d) and t=d+O(1) the right side is polynomial. The direction of each split matters. A code that may freely swap the roles of success and erasure loses that distinction.

More sharply, for k remaining candidates per group, untouched groups must fit into the success subtree. From each touched group retain any k−1 candidates on the erasure branch. These must fit in that subtree. Counting all leaves separately gives the U bound by induction, with a resolved single candidate per group costing one leaf. Together with the shift this gives T+1.

**Construction.** For g≤U(t,k), assign each group k distinct words of length t+1, no all-success word. Use 0 for success. When k=1 assign any distinct positive words. In the general case send y=min(g,U(t−1,k)) whole groups to success, reserving k−1 erasure continuations for each of the x=g−y other groups. Both subcodes exist inductively. Each of these x groups needs one peeled singleton in success. Assign it any distinct unused positive suffix. There are 2^t−1−ky available. If x>0 then ky+x≤kg−1≤2^t−1. A single candidate left within its group can realize arbitrary future bits by omitting the group or testing a known dead path. Prefixes with unresolved candidates require only the three allowed group splits. Distinct groups' requests combine by union. Reserve the zero word for absence and finish with a live-label call. This proves T+2. The extra code level is consequential. With t=5,k=4 the naive unexpanded success subtree would need 3·4+5=17 leaves in 16 places. This does not rule out a better mixed split.

For an explicit rate, the upper tail has exponential order 2^(t H₂((d−1)/t)+O(log t)) when d−1≥t/2. This follows from the largest term and its binomial probability at its own mean, between 1/(t+1) and 1. Sol multiplex's matching construction chooses length t words of weight d−1≥2 with the same sum of erasure positions modulo t+1, obtaining at least binom(t,d−1)/(t+1) by pigeonhole. Query different paths along each group's erasure positions. An identified survivor may cause one 1 to turn into 0. Once singled out, force the remaining scheduled bits conditional on that group. The residue distinguishes no flip or the position of a flip, so the words decode uniquely, and absence produces all zeros. Finish with a live-label call. This elementary labeling separates the possible transcripts. The upper and lower exponents agree. The function c H₂(1/c) increases continuously from zero to two on [1,2], yielding the stated root. Compare [general correlated group testing](https://arxiv.org/pdf/2412.17751), which studies statistical dependence and expected tests. This is a zero-error worst-case payload problem on a specified family.

## Fixed requests

Let L be least with binom(L,floor(L/2))≥g. Use d calls requesting the same local position in every group, then L calls requesting entire groups by distinct middle-layer codewords. Under loss the local singleton call acquires the survivor. Each healthy group is covered by a code bit absent from the damaged group's word. Without loss the first d cover everything. Unread paths specify the loss.

Any fixed scheme needs d separate singleton appearances in each group. In T' calls write A_i for the rows omitting group i, B_i for the rows requesting a chosen path of group i. The sets are disjoint and their combined size is at most T'−d+1 since the d−1 other local singleton rows belong to neither. If T'<2d−1 then |B_i|<d. For j distinct from i, B_i must meet A_j. Otherwise the chosen path of i could be read under every possible loss in j only through d distinct singleton requests of j, impossible. In a uniform permutation the event that every element of A_i precedes every element of B_i has probability the reciprocal of their combined binomial coefficient. The cross intersections make these events disjoint. This is the [Bollobás set-pair argument](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Bollobas/Bollobas.pdf). Thus T'≥max(d,min(2d−1,d+L−1)). For g=floor(2^d/d), L=d+O(log d) by the middle binomial bound.

## Checks

Python 3.13.12, unchanged b9d9f38042b039dbc5c89aa52d6ac6b9847d3640232db50ed20cf57545c82265, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. Evidence digest 0eb1d310d960193fedddb713e9c679dfe017440b522b62ce2db3e24ba5c69588. Run python3.13 -B cross.py then python3.13 -B fixed.py. Seven small exact minimax comparisons agree. All table maxima for 1≤t≤9, 2≤d≤t+1 compiled and acquired all needed payload indices on 6018 instances. The fixed construction passed all 70 parameter pairs through ten groups and eight local paths. 163656 aggregate charged operations of 180000. No timing, native runner or inferred model cost. These calculations do not address actual storage availability or name attribution.

Next determine whether the unexpanded U bound is attainable by retaining several different group sizes at once.

