# Removing logarithmic losses by smoothing biased killing probabilities

Same model as F126. Finite rooted tree depth T, total length ≤Z exp(T). Independent arc survival exp(−length) defines nominal leaf hit indicators. An admissible law matches the full joint distribution of every set of at most k such indicators. Write F_k for the infimum over designs of the supremum of the all-miss probability over admissible laws.

**Theorem.** Uniformly for T≥2, k≥2, Z/k sufficiently large and r=floor(k/2),

    −ln F_k ≤ r ln(Z/k) + (k−2r) ln ln(Z/k) + O(k).

Together with F126 the error around r ln(Z/k) is O(k) for even orders and for k≥ln ln(Z/k). In particular at each fixed even k the worst failure optimized over designs has exact order Z^−r. At fixed odd k there remains a factor ln Z between bounds.

## A heterogeneous count substitute

Suppose 0<q_i≤1/2 are kill probabilities. Set v_i=(1−q_i)/q_i, S=Σ v_i², M=max(1,max_i v_i), B=√(e(S+k)/k). There exists a joint law matching product marginals up to k-wise with all-kill probability at least

    exp(−O(k)) / [ B^(2r) · M^(k−2r) ]

provided M≤B. For even k the condition is unnecessary.

By finite linear programming duality one must bound the minimum product expectation of a multi-affine polynomial P of degree ≤k majorizing the all-one indicator on the cube. Indeed the primal uses a probability per configuration, with equality constraints on expectations of square-free monomials through degree k including the constant. Product probabilities are feasible.

Define g(y)=P(q_i(1+y_i) for all i). On the uniform sign cube g≥0 by multi-affinity since all inputs are valid probabilities. E g=E_product P=:a. At v one has g(v)=P(1)≥1. The [Bonami inequality](https://theoryofcomputing.org/articles/v009a029/) gives ‖g‖₄≤3^(k/2)‖g‖₂. For completeness, split g=A+y_n D. Integrating its fourth power gives E(A⁴+6A²D²+D⁴), bounded by (‖A‖₄²+3‖D‖₄²)². Use induction with degrees k and k−1 respectively and orthogonality. Interpolating ‖g‖₂≤‖g‖₁^(1/3)‖g‖₄^(2/3) gives ‖g‖₂≤3^k a.

Write g(tv)=Σ b_j t^j. Cauchy on the sign coefficients and Parseval give

    |b_j| ≤ 3^k a √(S^j/j!) ≤ exp(O(k)) a B^j,

using (k/j)^j≤exp(k/e) for j≥1. For even k sum these bounds at t=1. For odd k, g(−v/M)≥0 by positivity. Therefore

    b_k ≤ Σ_{j<k} |b_j| M^(k−j) ≤ exp(O(k)) a M B^(k−1)

when M≤B. This gives the lemma. Independent biased bits with a single tiny q show that dependence on M cannot generally be discarded, even when S is small compared with the square of the number of bits. For example choose n−1 fair bits and q_n=n^−1/3. For any matching law the all-kill probability is bounded above by q_n/Σ_{j≤r} binom(n−1,j), by conditioning on the last kill and using the square of the sum of all sign monomials of degree ≤r, normalized to one at all kills.

## Make the quadratic cost finite

As in F126 expose the prefix to T−2. With probability ≥1/2 at most N=ceil(2 exp(2)Z) paths to crossings at T−1 have surviving prefix, since those crossings have disjoint unit continuations. In the unit slab between cuts generate independent Poisson candidates along arcs with time-dependent intensity

    R(t)=min(8/(1−2t),L) for 0≤t<1/2,
    R(t)=L thereafter,       L=8 ln(N/k).

A candidate kills with probability q=1/(2R(t)). Independently run ordinary hazard 1/2, restoring total hazard one. For each covered path select the first candidate, identifying duplicates. The expected number of uncovered paths given a good prefix is at most N exp(−L/2)≤k. Further, the expected squared v of the first candidate on a path (zero if none) is O(1). Indeed before capping, the probability of no candidate up to t is (1−2t)^4. Integrate 4 R(t)^3 (1−2t)^4 up to capping. On reaching the cap, which has probability (8/L)^4, the remaining squared v is at most 4L². Thus the expected sum S over distinct selected candidates is O(N).

With conditional probability ≥1/2 at most 4k paths are uncovered and S≤C N by Markov and union bounds. For these good realizations replace selected kills by the lemma's joint law. Use an upper bound B'=√(e(CN+k)/k) throughout the proof instead of the actual B, so M≤2L≤B' once N/k is large. All other coins stay nominal. A path encounters at most one selected candidate since all marks on shared prefixes are common. Each joint law on at most k terminal outcomes is therefore preserved even conditional on the prefix and candidate positions. Use nominal laws on bad realizations.

All selected kills occur with probability ≥exp(−O(k))(k/N)^r L^−(k−2r). The independent half-hazard also kills all uncovered paths with probability ≥(1−exp(−1/2))^(4k) by positive association of path failure. This proves the claim.

## Evidence and barrier

Sol odd_cut tested the uncapped singular scheme against disjoint two-unit paths at T=2. With intensity 5/(1−t), kill probability (1−t)/5, and matching conditional on positions and all other kills, the smallest relevant q imposes a further O(n^−1/5) loss at odd k on n paths. See review.md. Disjoint paths themselves admit constant-bias thinning. This is a barrier for the conditional proof.

Python 3.13.12, python3.13 -B check.py. Exact rational transform on six unequal variables with orders 2 through 5. Checked degree, positivity, expectation, extrapolation, norm and odd sign bounds. The additional one-small-bias check only evaluates the order-three kernel formula at q_n=1/n. It does not simulate the Poisson process. Charged 92328 of 180000. Inference costs unknown. Manifest c3fcf732976541da2c7a45cc535c64346da1d19a017be5f0bd4b653bc742b2d3. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Compared with [Peled, Yadin and Yehudayoff](https://arxiv.org/pdf/0801.0059) on the common-bias extremum the point here is a heterogeneous bound, sufficiently uniform to pay only a second moment of inverse bias for even k. The sign-cube norm bound is standard. Can the odd loss be removed by a coupling that matches only unconditional leaf laws?

