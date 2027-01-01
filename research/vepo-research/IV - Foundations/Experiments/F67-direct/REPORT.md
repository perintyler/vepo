# Exactly two waves of mixed measurements

There are d unknown rational vectors of length n, each summing to one, with either sign allowed. Every measurement is an arbitrary rational linear form across all entries. A deterministic protocol must identify one provably nonzero coordinate per block. Over one wave the exact cost is d(n−1). Over two waves it is

    d min_{1≤a≤n} (a + ceil(n/a) − 2).

This is an exact direct sum even with mixed measurements. For unequal lengths use the sum of the individual formulas. This extends the single-element setting of [Rossman's affine search bound](https://users.cs.duke.edu/~br148/single-element-recovery.pdf) in F66 to simultaneous outputs. A successful output must be fixed on the final affine fiber, since a nonconstant rational affine form attains zero. The signs and absence of extra promises matter.

## Proof

Let W contain the initial block sums and the first batch. Write U_i for its intersection with measurements supported entirely on block i. Put a_i=dim U_i, including the sum. Choose answers independently on these direct summands. Any such assignment can be extended linearly to all of W and realized by some input. The projection of the resulting input fiber on each block is exactly the fiber of the corresponding U_i. Indeed adding a full block to the measured space requires consistency only on that intersection.

By the one-wave adversary of F66 applied to coordinate support, choose these pure answers so every nonzero response in U_i requires a form of support size ≥ceil(n/a_i). Directly, the span of all shorter forms in U_i has a basis of ≤a_i such forms. Its combined support misses a coordinate. Place a unit vector there to define the pure answers.

After seeing this transcript, the final batch fixes the same set S_i of coordinates in block i for all outcomes of this batch, because membership in its total measurement span is independent of observed values. These coordinates cannot simultaneously vanish on the earlier block fiber. Otherwise a consistent word of final answers would leave no possible output for that block. Equivalently U_i contains a form supported in S_i with known nonzero value by linear consistency of the zero constraints.

Choose such a form of minimal support T_i. The subspace of U_i supported on T_i is one-dimensional. If larger, some nonzero combination supported there has value zero. Subtract a multiple to cancel one entry in the chosen form, contradicting minimality. Thus acquiring all coordinates of T_i requires at least |T_i|−1 new dimensions modulo U_i. The final measurement space contains the direct sum of these enlarged pure spaces. Counting its dimension minus d shows that both batches together use at least

    Σ_i [a_i−1 + ceil(n/a_i)−1].

Mixed dimensions that now reveal private information were already charged in the first batch. The matching upper bound partitions each vector into a nearly equal parts, measures all but one part sum, then measures all but one coordinate inside any part with nonzero sum. The last value is inferred. With an empty first batch the same proof yields the one-wave result.

## Scope and evidence

Sol mixed_linear independently proved the two-wave result by bounding supports of all subspaces of small incremental rank. A minimal circuit reduces this step to the one-dimensional observation above. Sol also analyzed two blocks of size three. With three probes, if both blocks remain unresolved before the last scalar, guaranteeing progress on each requires fixing two previously unfixed coordinates in each. This would need four dimensions beyond the known sums. A first pure probe can be answered leaving its block unresolved. A second probe focused there leaves the other untouched. If the second touches the other, it can be answered leaving both unresolved since the directions are independent across blocks and a new nonconstant coordinate in a pure untouched direction can be set to zero. For a mixed first probe no coordinate is fixed. Two probes together cannot span an entire pure block dual. If they fix a coordinate in each block, these two coordinate directions must be the projections of the first probe modulo the known sums. They are unique when they exist. Answer the first probe consistently with both being zero, then the second the same way if both are fixed. If only one becomes fixed it can be made zero. This rules out three even with full adaptation there.

For larger instances the proof currently reaches only two waves. After receiving a mixed response x+y=s≠0, exposing x fixes y and ensures one nonzero. Thus later new pure responses cannot simply be picked independently. A nontrivial extension must account for how many mixed dimensions were previously paid for and where their dependencies land.

Python 3.13.12, deterministic python3.13 -B verify.py, seed 67. Exact rational enumeration of 4500 coordinate subsets on 120 first batches, with 53 having irreducibly mixed measurements. For every block, the script independently finds compatible pure responses killing all supported forms of small incremental rank. Summed lower bounds attained the formula on 60 generated batches and exceeded or equaled it on all. The check covers neither all possible rational batches nor later adaptive play. 80000 structural units reserved for this check, additional allowances unused. Manifest f7b0832c4315430c62fc753b2408f4b9e574d70b09683e83c69420d1f3f181fe. No timings or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next explore matroid density as a joint potential across later waves.
