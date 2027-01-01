# Equal expected audit work can cost one bit or almost nothing

Use F91's stable named two-call model at peak risk n/(2(n−1)), requiring maximum total savings n²/4. Call an audit fair when every singleton saves n/4 submissions in expectation. Unless specified the seed may use arbitrary probabilities. We count ideal Shannon entropy and support of the initial batch selection.

**Theorem.** For n a power of two tending to infinity, exact fairness is attainable with n+o(n) choices and entropy log₂(n−1)+o(1) while protecting every fixed larger set. If selection must be uniform over a list, even allowing repetitions, the minimum length is 2(n−1) for n≥4. If the menu of unoriented cuts is kept minimal, exact fairness likewise costs one extra bit over log₂(n−1). With that menu and no extra bit, relative error of order 1/√n in expected work saved is necessary and sufficient along powers of four.

## Moment requirements

By F91 every policy opens with a balanced cut, stopping on a single hit. Let X_i=−1 for selected paths, +1 otherwise. Fairness means E X_i=0. All pair separations must equal the peak by averaging over pairs, hence E X_i X_j=−1/(n−1) off diagonal. The probability two distinct names are both selected is (n−2)/(4(n−1)), whose reduced denominator at n divisible by four is 2(n−1). This proves the uniform lower bound. A normalized Sylvester matrix with both orientations of every nonconstant row meets it. Complement symmetry bounds the probability of exactly one hit on larger sets by 1/2.

For any fair design with the required pair correlations, the sum T on k columns has mean zero and variance k(n−k)/(n−1)≤k. At k≥4 the chance of T=k−2 is at most k/(k+(k−2)²)≤1/2 by the one-sided variance bound. For triples, expanding the indicator gives 3(1+1/(n−1)−E X_i X_j X_h)/8. Thus it suffices to bound every triple product mean below by −n/(3(n−1)). All constructions stop only on a single hit and otherwise scan the complement.

## Unequal probabilities

Take q groups of m paths each, n=qm. Both sizes are powers of two, m=2^d, d even and at least four. Index groups by z and positions by d-bit words i. Use any H×q sign array with balanced orthogonal columns (delete the constant column from a normalized Hadamard matrix of order H>q, then retain q columns). Sample a row Y uniformly when required. For binary words write χ_a(i)=(−1)^(a·i) and w_a=(−1) to the power of the sum of products of consecutive disjoint bit pairs of a.

* With probability q/(n−1) for **each** nonzero a set X_(z,i)=Y_z w_a χ_a(i).
* With remaining probability (q−1)/(n−1) use a fair doubled Sylvester cut on q groups, keeping each group intact.

Each row is balanced. Marginals vanish. Across groups the first component contributes zero to a pair and the second contributes −1/(n−1). Within groups for distinct positions the signed character sum over nonzero a equals −1, giving (−q+q−1)/(n−1). For triples the second component cancels, and the first has magnitude at most q(√m+1)/(n−1). Indeed the sum of w_a χ_a(t) over all a factors into d/2 sums each equal to ±2, and removing a=0 changes it by one. Since √m+1≤m/3 this meets the requirement.

The number of choices is at most (m−1)H+2(q−1). For every q=2^l growing, H can be chosen just above q with H/q→1. Tensor order two and order twelve matrices. The fractional parts of j log₂12 for positive integers j approach zero from above by irrational rotation (two close multiples give a small positive or negative step, and repeated negative steps cross an integer). For any fixed positive tolerance choose one such j, then multiply 12^j by a power of two to lie just above every sufficiently large q. Choose d even near half log₂n, so m and q both tend to infinity. Hence the support is n+o(n). Its log bounds the entropy above, and F91 bounds it below by log₂(n−1). This is an asymptotic existence construction. It gives no uniform-list shortcut and does not require an unproved Hadamard conjecture.

At n=128, q=8, m=16, H=12 the support bound is 194 versus 254 uniform choices. Sol fair_design independently found a smaller counterexample at n=16 by taking eight pairs and H=12, using one path per pair with probability 8/15 and the doubled eight-group menu otherwise. The generic large-m bound is unnecessary there. Direct subset enumeration verifies all risks for this specific array. Entropy is approximately 4.686 bits versus log₂30.

## Keeping the minimum number of cuts

The n−1 unoriented cuts must form Hadamard rows with uniform weights by F91. For orientation biases b_j in [−1,1], the vector of mean signs is the corresponding linear combination of orthogonal rows divided by n−1. Its largest absolute entry δ is precisely the maximum relative imbalance in singleton savings. Thus

    Σ b_j² ≤ (n−1)² δ².

Fairness forces every bias zero. With no entropy beyond the row index, all biases have absolute value one, so δ≥1/√(n−1). Conversely for n=4^s≥64 use the Sylvester rows χ_a multiplied by w_a above. Then δ≤(√n+1)/(n−1). Include the constant positive row temporarily. All odd moments of one or three distinct columns have magnitude 1/√n. For triples the indicator expands as (3+ΣX_i−ΣX_iX_j−3X_1X_2X_3)/8, with expectation ≤(3+6/√n)/8. For four columns the expansion is (4+2ΣX_i−2ΣX_iX_jX_h−4X_1X_2X_3X_4)/16, where the last product has mean zero or one. The expectation is ≤(4+16/√n)/16. Both are ≤1/2. Larger sets follow by the second moment from F91. Removing the constant row completes the guarantee.

## Scope and evidence

Compare [Gavinsky and Pudlák, Theorem 3.2](https://arxiv.org/pdf/1503.08154) for entropy of pairwise independent bits. Our output bits have a fixed sum and negative correlation, with additional one-sided intersection constraints. The construction uses pairwise independence within one component and independently controls triple products. Sampling entropy is distinct from CPU cost, expected fair-coin flips and communication of a realized batch.

Python 3.13.12, python3.13 -B verify.py. All 65535 nonempty sets at n=16, algebraically compressed pair and triple profiles at n=128, and all triples at n=64 (peak 30 out of 63, imbalance 1/7). Charged 120802 under 180000. Manifest d184287ec890a483046114a42c7ef6f4ea6a027f6948116a2381aa91b0426ba5. No benchmarks or inference counts. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 4f65fc42da56f52d057c12b96bdc0e4122d29f4585b4cd6cc451685af65f02de, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next, when can two independent auditors reuse one seed without compromising verification across proposals?

