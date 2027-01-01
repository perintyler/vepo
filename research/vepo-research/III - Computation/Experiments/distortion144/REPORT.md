# A sharp price for compressing the request dictionary

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Private first-loss rows, p independent fair availability bits, arbitrary separate payloads, all singleton records required. Every row follows the same deterministic causal policy, with no cross-row predictions. Its dictionary contains all ordered lists it can submit on any input. This measures the number of possible calls at saturation. Count submitted positions per row including failures. Let r denote that row's actual losses.

## Correction and theorem

The literal two-success premise in the plan is insufficient. Sol found a counterexample. Submit everything once. On failure keep the missing path as a sentinel. For each still unknown path x, submit x followed by the sentinel. This fails and identifies x's status. Retrieve known healthy subsets in each of two balanced blocks. At most two successes, at most 4p positions, and at most 1+p²+2·2^ceil(p/2) labels suffice. This violates the total-appearance limit on most masks. Thus the use of a success budget to describe the hazard139 optimum in ties142 and ends143 is shorthand for the original r+k **total** limit, or policies forbidding repeated known failures. Their scheduling claims for the displayed policies remain valid. Unrestricted repeated failures change the optimization problem.

Under the inherited r+2 total appearance cap, allow at most 2^(p−s) distinct ordered lists, with log₂² p ≪ s ≪ p, integer s. The optimum expected submitted positions are asymptotic to

    (p/2) · s / log₂(p/s).

The upper bound even fits that many physical calls on the entire cube using a causal schedule. The lower bound permits arbitrary ordering, overlapping successful lists, and repeated errors charged against the cap. This is a dictionary result for row-local policies. Arbitrary inter-row coding or an instance-dependent dictionary under a weaker average bound is outside the claim.

## Converse

An extra appearance is one that gives no new diagnostic. There are at most two. Include the first extra in the first phase, or finish if there is none. Let T count first-phase calls and U remaining unexposed statuses. Suppose some first-phase call has width ≤d. Change all unknown positions of that list to healthy and keep earlier observations. That call now spends the first extra, including when it returns a known error. Only one future success is possible. Its list B (possibly empty) must agree with the original healthy set off the chosen list. This Hamming-neighborhood bound was independently derived by Sol. For d=floor((1−ε)s/log₂(p/s)) the probability of any such call is bounded by

    (2^(p−s)+1) 2^(−p) Σ_{i≤d} binom(p,i) ≤ 2^(−(ε+o(1))s).

Here log₂ volume ≤ log₂(d+1)+d log₂(ep/d). Each first-phase appearance reveals at most two statuses in conditional expectation by geometric stopping. Afterward one extra remains, forcing every unknown in every next query by the all-healthy continuation. Given U=u, exposing at least u/2 statuses takes ≥u/4 calls in expectation, each costing ≥u/2. Thus any policy competitive at the proposed subquadratic scale has E U=o(p). It follows that E T≥p/2−o(p). Since T≤p+2, exceptional masks cost only o(p) in this count. Charge d per call elsewhere, then let ε decrease to zero.

## A constructive one-sided cover

[Cooper, Ellis and Kahng, Asymmetric binary covering codes](https://people.math.sc.edu/cooper/codes.pdf) study directed binary balls, direct sums and asymptotically optimal fixed-radius covers. We use their covering viewpoint with complemented orientation, a growing total radius, and a simple explicit block scheme. The causal step is to submit a short deletion set alongside each risky probe. A success then leaves a record set describable by a cover center. No cover search is needed.

Let L=log₂(p/s), S=s+2, Q=ceil(2 log₂ p), b=floor(L−2 log₂ L−4), g=ceil(S/(b−1)), m=gb(2^b−1). Eventually b≥2, S≤m=O(p/L²), g∼s/L and Q=o(g). Use g disjoint blocks in the first m positions. In each, label b positions with each nonzero b-bit vector. XOR the labels of the healthy positions. If the syndrome is nonzero and a healthy position carries it, delete one such position. Otherwise delete none. The retained set either has zero syndrome or lacks every copy of the syndrome label. The fraction of possible retained masks per block is at most 2^(−b)+(2^b−1)2^(−2b)≤2^(1−b). Conditioning on one missing label class leaves the other columns spanning the vector space. Hence the retained masks occupy at most 2^(m−S) possibilities. Compute the ≤g deletions once per row by a scan, with O(m) word operations and O(m) or less additional storage.

## Executing the cover

Before the first success, i statuses of an increasing prefix have been determined, all healthy records still pending. Request the next Q fresh positions (clipped at p), extending through S if necessary. Include these certified healthy records in the same request, ordered by index.

* When i<m include every known healthy position in the first S.
* When i≥m include the precomputed deletions for the first m.

Failure strictly advances i. With no fresh left, perform the indicated known-only retrieval if nonempty. After a success, or if this list is empty, retry the entire outstanding set in increasing order, dropping each reported failure. This spends at most two extras. Group the first phase by increasing i and exact list, then the second phase by decreasing outstanding length and exact list. At most (p+1)2^m first-phase calls occur. Early success clears the first S positions. Late success leaves the retained center on the first m, unchanged under retries. So second-phase calls number at most 2·2^(p−S). The sum fits the budget for large p. Scheduling can bucket realized rows only.

Charge Q+g per first-phase call to at most r+1 calls. Charge another S for each of at most m+1 early calls. Success with fresh still remaining has probability at most p·2^(−Q) by a union bound and costs at most p² thereafter. Otherwise a last retrieval costs at most p. Total mean is at most

    (p/2+1)(Q+g)+(m+1)S+2p ∼ ps/(2L).

These are submitted positions, with framing, host CPU and observable stream errors separate. Nothing requires instantiating an exponential codebook.

## Finite checks and limitations

Python 3.13.12. Run nice -n 15 python3.13 -B on test.py and redo.py for enumerated covers and schedules. The first stopped at its conservative 1.1 million appearance guard during p=14. The second used 1868250 appearances and 53960 code inputs, completing that case and a fixed-prefix comparison. At p=14, b=2, two copies, one block, S=3,Q=4, the construction averaged 39.3199 positions and 3776 calls on the cube. Keeping the early selection throughout used 41.5589 and 1536. Balanced blocks used 45.5 and 254. Forced retry used 82.25 and 16383. The unconstrained hazard139 optimum was 35.0496. These small settings illustrate the mechanism and fragmentation, outside the asymptotic parameter prescription.

sentinel.py overflowed a final float conversion. replay.py uses integer bounds and normalized ratios. The sentinel used mean 44.9994 positions and 346 staged labels at p=14 and violated r+2 on 16341 of 16384 masks. The upper-bound ratio to the limiting formula at s=√p was 5.36 for p=2^32 and 1.061 for p=2^800. These last values are arithmetic only. The sphere argument and syndrome count are independent proof targets. Next find the exact price of allowing repeated diagnostics and test whether a native Vepo stream preserves that distinction.
Evidence manifest SHA-256 8aefe78f1b9595d66ad65fb3752f98846bba4e49afa3a2381182c70c04d08302.
