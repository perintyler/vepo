# Feedback needed to compress almost all worker observations

The F195 problem has t independent four-bit rows ab OR cd, unrestricted inputs and a deterministic worker sending b bits after R private adaptive batches. Give the worker t+e reads and the verifier 3t+d private reads with no feedback limit, with e,d nonnegative integers. Answers must be forced by the verifier's own reads under any message. The actual worker message must always succeed.

Write

    L = b + log₂ Σ_{i=0}^{min(e+d,t+e)} binom(t+e,i),     δ=L/t.

If b,e,d are all o(t), every successful protocol needs an unbounded number of worker rounds. In fact for δ>0 tending to zero it needs

    R ≥ (1−o(1)) log(1/δ) / log log(1/δ).

The zero-slack zero-message case is impossible. For any fixed R the traffic remains linear at sublinear spare work. This applies to irregular schedules, even dropping some tasks completely or probing multiple entries in one pair. An abstract history compression example below rules out improving the leading round bound by using only the recovery property in this proof.

## Recovering the observation history

Give each of the 2t pairs exactly one zero with independent fair orientation. This is a distribution of worker experiences. For each complete worker transcript let S be its s distinct touched pairs. Now complete each untouched pair against the verifier by answering one first and zero second on distinct reads. This does not change any worker action. It is consistent with one completion because the worker never looked there.

Every verifier must see a zero in each pair, against the full input space. Thus it spends at least 4t−s reads plus one for each touched pair in which it starts on a one. In particular s≥t−d, and there are at most e+d such mistakes. Encode those pair indices by rank in sorted S, padding the universe to t+e. Given S, the message and that error set, simulate the verifier with first answers one outside S or at errors, zero otherwise. Repeat consistently. All pair orientations are recovered, hence also every worker action. The verifier in the actual problem has no access to this auxiliary information.

Let N_j be the expected number of distinct pairs first touched from batch j onward. Set N_{R+1}=0. Given the preceding worker transcript, the fresh orientations in each batch are independent fair bits, while old answers and the batch addresses are determined. By the entropy chain rule the residual transcript entropy before batch j equals N_j. The touched set through batch j is already known there. Only the pairs first touched strictly later must be described. By entropy subadditivity and binary entropy concavity their random subset costs at most 2t H₂(N_{j+1}/(2t)). Therefore

    t−d ≤ N_1,      N_j ≤ L + 2t H₂(N_{j+1}/(2t)).

Sol rounds_slack independently derived the recurrence. The right-hand map normalized by t is bounded by δ+x log₂(6/x), with x=N_{j+1}/t and the continuous value at zero. Iterate from zero until reaching 1−d/t. The first step is δ. Each further upper iterate below one increases by a factor at most 1+log₂(6/δ), by monotonicity up to one. Taking logarithms gives the stated bound. A sharper conclusion R≥t/b under exact saturation and one probe per row requires an extra restriction (F195).

## A limitation of counting addresses

Consider only t private binary replies at distinct adaptive addresses in a universe of size 2t. Require exact recovery from the final unordered set of addresses plus a single bit. This relaxes away certification, including how the verifier would learn the addresses. It obeys the same recurrence with L=1.

Take K≥10 and K+1 batches of sizes n_0 through n_K, n_K=1. Let n_{j−1}/n_j equal two for j=1 through 6 and floor(j/2) thereafter. Let t be the sum. Use disjoint address regions for the batches. The first batch is fixed. For j=1 through 6 encode each previous group of sixteen responses as a subset of eight of twenty addresses in the next batch. There are at least 65536 such subsets and n_j is divisible by eight. Later, for r=floor(j/2), encode each previous group of r replies by selecting one of 2^r addresses. Send the final reply. The address set now reveals all prior replies.

The first six transitions spend less than 1.5 n_0 addresses beyond the selected ones. Starting at j=7 the extra per step is bounded by 2^r n_j, initially n_0/24, and shrinks by a factor at most 1/2 because the next divisor is at least four. Thus the extra fits within t≥(2−1/64)n_0. Since log t=K log K+O(K), these examples meet the asymptotic round lower bound along a sequence. They give no protocol for the original verification problem. To go further one must exploit the verifier's actual access or other full-domain constraints. Compare [round hierarchies for query algorithms](https://arxiv.org/abs/1702.05678). The entropy argument here concerns the cost of privately acquiring guidance while the other party must independently certify the outputs.

## Replay

Use python3.13 -B bound.py for finite recurrence examples and region counts. Run channel.py for six histories on 30586 selected addresses within 54232 reserved, including constant and seeded replies. 1001 log-volume terms, 41 size calculations of at most 50 levels and 390928 catalog and address units. Inference unknown. Saved e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 50ddc1e08fc142987fdfc314a883774e23090b244d806b7b1888e30907fcfc3e.

Next make the relaxed address channel observable to a verifier at a quantified price, or obtain an obstruction from joint histories rather than entropy alone.
