# Simultaneous bypass optimality with an arbitrary initial forbidden set per reader

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Offline ordered stream, K independent exclusive readers. Each initially allows some identities and forbids others. Any routed request succeeds and replaces the reader's forbidden set with just that identity. Bypasses are optional, paid, and leave state unchanged. A worker may remain unused. The initial sets can encode guard99 uncertainty. Failure *during* this model is excluded.

**Theorem.** Greedily keep the next request if the retained prefix plus that request has any feasible assignment, allowing the prefix to be reassigned. Otherwise pay externally. One final assignment of the kept subsequence simultaneously minimizes the number of paid occurrences of every identity. The precise dual below uses only the original stream. This extends colors100. The original [zero-size color discrepancy theorem](https://arxiv.org/pdf/1404.5548) concerns empty readers and no bypass. The proof uses the classical [augmenting path characterization of maximum matching](https://web.eecs.umich.edu/~pettie/matching/Berge-matching-observations.pdf). The per-color generalization and moving capacities are research results here, with no priority claim.

## Rank and feasibility

Write E_c for readers initially allowing c. At cut i let q_c(i) be maximum matching size between initial readers and the first i requests augmented by K extra copies of c, using **only** initial eligibility. Dummies are mathematical placeholders and never executed. By bipartite matching duality,

    q_c(i) = min over color sets D containing c
             |union of E_d for d in D| + number of prefix requests outside D.

Indeed a vertex cover can take the reader union and the outside occurrences. Conversely take all colors with all their eligible readers in the chosen cover. All other occurrences must be covered. Omitting c from this set forces payment for K copies, no improvement. Hence q is nondecreasing, grows by at most one per step and stays fixed on its own color.

A word is feasible exactly when every interval (i,j] has c excess at most q_c(i), for each c. Excess counts c minus all others. For necessity, at cut i the used readers can be matched to their first real occurrences. Further unused readers initially allowing c can be matched to copies. Each of these readers contributes at most one interval excess. All other readers must begin with another color if used and contribute at most zero.

For sufficiency make a predecessor graph. On the right put each real request. On the left put all initial readers and all real requests, with edges from an eligible reader or any strictly earlier different color. Saturating the right side gives disjoint increasing chains. In a nonempty Hall test set let the latest member be at j with color c, let D be all its colors, and let i be the latest member not c or zero. Its neighbors include every left position through i, every non-c after i through j, and the reader union for D. Its size is at most the prefix positions in D through i plus c occurrences in (i,j]. The claimed inequality implies Hall's condition exactly by the displayed upper bound on q. Empty cases are immediate.

## Why rejected steps do not distort the other coordinates

For a feasible retained prefix ending at t define

    a_c = min over i≤t of q_c(i) − excess_c((i,t]).

This is exactly how many consecutive c jobs can be appended. Intervals starting inside the appended run have the same q_c and cannot bind sooner. Other colors only lose excess across the join. In particular a_c is the maximum possible number of readers eligible for c at the end of an assignment of this prefix. Appending c decreases its slack by one, and another color's slack becomes min(new q, old slack + 1).

Suppose d is rejected. In **every** feasible assignment, every used chain must end in d and every unused reader must forbid d. For any c≠d match all current chain heads to their initial readers. Extend this matching to maximum size in the q_c graph while keeping every original head matched. Standard augmentations preserve covered vertices. Split the original chains at every newly matched real occurrence, and reassign each resulting chain to the reader matching its head. This is feasible, so every resulting chain still ends in d. Readers matching copies are unused and allow c. Hence at least q_c readers are eligible for c, proving a_c=q_c. This proof avoids assuming that splitting at an arbitrary internal event necessarily exposes a non-d predecessor.

Also the retained prefix already contains at least |E_d| real d occurrences, since all those readers are used and end in d. Additional copies of this rejected d can never raise any current or future initial matching rank. At most |E_d| copies can be matched, and retained occurrences suffice. This applies separately to all earlier rejections. Raw and retained q therefore agree at corresponding cuts.

Consequently on the *raw* stream update each slack independently. Start at q_c(0). Decrement on c, clipping at zero and charging one bypass at an attempted negative step. On every other symbol increment up to the new q_c. At rejection all other slacks are already maximal and stay fixed. This exactly reproduces greedy selection.

## Certificate of optimality

For c a disjoint family of intervals gives a lower bound by adding positive parts of raw excess minus q_c at each left cut. Any schedule's retained prefix has no larger rank. Skipping non-c inside only worsens the excess. For equality, cut the c slack walk at each strict upper truncation, starting a new stretch immediately after the truncated step with slack q_c at that cut. In every stretch containing charges, take the interval through its last charge. It starts at capacity and ends at zero, with no upper truncation inside. Raw excess is the starting capacity plus exactly its charge count. These disjoint intervals attain the bound. The argument also handles K=0. This yields separate exact dual certificates yet one jointly optimal assignment. A promising Lean target is the head-preserving augmentation and interval decomposition. The Sol paper review independently supplied both arguments.

## Finite checks

Python 3.13.12, run python3.13 -B test.py. Two identical passes over 180345 cases each. Enumerate every ternary word through length six for each multiset of zero to three forbidden-subset masks, including readers forbidding everything. Compare independent componentwise optimization allowing voluntary bypasses, disjoint-interval DP, greedy slack decisions, prefix matching feasibility, raw and retained ranks and final chronological chain replay. All agree. The test uses the small-alphabet subset formula. Maximum matching gives a polynomial alternative. Sequence A A B A A with two empty readers and one initially forbidding A still forces one A bypass even though B could activate the third. Online selection is distinct from irrevocable assignment. Next account explicitly for uncertain failed switches during execution.
Evidence manifest SHA-256 cab8e25f7f9d0c1529db45f9911e38482eec5cf81a3ef465a979b18c4b3252a3.
