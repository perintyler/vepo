# What limits a worker that gets only two rounds?

Consider t independent rows ab OR cd, all inputs allowed. A deterministic worker uses t private reads, and the verifier has 3t more reads to answer all rows with an honest message. Every message must give true outputs or rejection. Computation and verifier feedback are free.

* With two worker batches and exactly one read per row, the optimal message length is **ceil(t/2) bits**. The paired Vepo protocol F194 attains it in three verifier batches. Moreover any R worker batches with one read per row need at least ceil(t/R) bits.
* Even with arbitrary assignment of the t reads, two worker batches require at least t/5 bits. For t=3 they require two bits. The first worker wave size and number of repeated rows give more detailed bounds below. The exact unrestricted two-batch constant is open.

This is an exact-verification version of a round question. Compare [adaptivity hierarchies in property testing](https://arxiv.org/abs/1702.05678). Here a second party independently verifies all answers subject to its own cap and no accessible record of the worker's observations.

## Counting private observations

Restrict the worker to inputs with a single zero per pair. At any worker leaf let S be the set of touched pairs and s its cardinality. For each untouched pair answer the verifier with one on its first distinct read and zero on the other. These completions preserve the worker leaf. Every certificate must find a zero in every pair, forcing cost at least 4t−s. Thus s=t, so the worker touches new pairs at every step, obtaining all 2^t possible reply histories. Every first verifier probe on a touched pair must hit zero.

Given the message and S one can recover the whole worker history. Simulate the verifier on these hard replies, using zero first for S and one first outside S. Its successful path visits every pair, revealing all orientations, and determines the worker's path. This is a counting device only. The real verifier has no knowledge of S.

Fix any reachable history just before a batch of w probes with n worker probes remaining including that batch. Its w addresses are determined. For one probe per row only the n−w later rows have undetermined pair selection. The 2^n descendants must therefore fit into M times 2^(n−w) combinations of message and S. Hence M≥2^w. Some batch sees at least ceil(t/R) reads. For two worker waves F194 matches this even for odd panels by sending the unpaired row's first bit.

## Irregular assignments

Let u first-wave positions and p=t−u second-wave positions be used. Each possible first transcript requires at least 2^p messages since it fixes all remaining addresses. Globally there are at most binom(t+p,p) possible S because t+p pairs remain after the first batch. Thus

    log₂ M ≥ max{p, t−log₂ binom(t+p,p)}.

If p≤t/5, the entropy bound gives log₂ binom(t+p,p) ≤ (6t/5) H₂(1/6) < 4t/5. Otherwise the first term suffices.

For a refinement, touching both pairs in a row with both replies one forces at least three reads in that row. Answer zero on the first hidden bit and one on the second. A passing certificate needs that second bit and its mate, after the other hidden bit was spent. A singleton always costs at least three on suitable completions, a double at least two, an untouched row four. Costs add under the product restrictions of any fixed worker leaf. No first batch can therefore query two pairs in the same row (consider both replies one). In wave two no fresh row can receive two probes, nor can any previous one be revisited after answering one. In these arguments the indicated worker replies are consistent with mixed pairs so the touched positions are distinct and fixed at the leaf. For i old rows revisited, i new rows are skipped. Replace the binomial bound on S by

    Σ_i binom(u,i) binom(p,i) 2^(p−i).

This gives a real lower bound of 10.00695 bits at t=44, hence at least 11 whole bits, against 22 for the regular scheme. These lower bounds do not prove an advantage for skipping.

## The three-row obstruction

One bit forces p≤1. With p=0 fixed positions require three bits. At p=1, the four first-wave histories must choose four distinct second-wave pairs since each has two reply extensions. Both old and both new pairs must be used. Relabeling within candidate pairs and swapping the two new pairs leaves just three placements, subject to revisiting only a zero. For each placement there are eight possible assignments of message polarity up to exchanging both messages. The exact F193 corrected verifier recursion rejected all 24. Two bits work by F194.

Sol uneven_worker pointed out that on mixed inputs only, one can use those four addresses as an implicit index. Try the zero suggested by the last reply in each candidate pair. At least one hits. Extra hits give enough spare reads to correct first-wave errors by choosing a common radius-one estimate for two candidate histories and allowing both errors for three or four. This argument does not apply when a selected pair can pass. Additional small pair tests in pairs.txt and third.txt show that coexistence of two histories can change with another common zero. They do not imply a general converse.

## Replay

Use Python 3.13 with -B and PYTHONPATH set to the sibling F193-three experiment for game.py, pairs.py and compare.py. Run rate.py for the counting bounds. Counts 17938+736+420 solver states and 811 placement-count computations. Inference costs unknown. Saved e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 88b2c37a04510665f2234fde6c83bed233f10f95d8642a6aa6c83db897144b11.

Next generalize the history versus remaining choices inequality beyond exact saturation to see whether a small extra acquisition budget or a growing number of batches can remove the linear traffic cost.
