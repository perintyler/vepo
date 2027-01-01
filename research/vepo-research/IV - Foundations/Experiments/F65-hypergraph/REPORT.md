# The geometry of a team changes the cost of finding an interaction

For a set of sites A let u(A)=∏_{e⊆A} c_e be a positive rational observation with unknown factors on subsets of sizes 2 through k, k≥2. Thus the anchor and singleton values are one. The grand total is supplied and differs from one. A witnessed failure of factorization needs the three evaluated values u(P∪Q), u(P) and u(Q) on disjoint teams with u(P∪Q)≠u(P)u(Q). In the ordered case every position of P must precede every position of Q. Positions can be omitted. Assume m sites and private randomness with constant bounded failure probability, fixed observations, no false returns.

For fixed k, unconstrained teams require O_k(1) additional observations in one wave. Ordered teams require Θ(m) in one wave. In two waves O_k(log² m) suffice and in three waves the optimum is Θ_k(log m). The constants in these upper bounds can grow exponentially with k. The results measure oracle calls. They assume stable exact values and the stated multiplicative model.

The argument works on log observations F, a multilinear polynomial in the membership bits, with weights log c_e. All zero tests below only require equality of products of rational observations, separating alternating signs. The elementary fact used twice is that a Boolean input with independent fair bits evaluates a nonzero multilinear polynomial of degree at most k to a nonzero number with probability at least 2^(−k). Fix outside one maximum degree monomial. Its coefficient survives, and at least one Boolean assignment to the remaining variables is nonzero by uniqueness of multilinear representation.

## Free versus ordered cuts

Assign each site independently to one of two teams, then retain each independently with probability half. Any particular active edge crosses with probability at least half. Conditional on a crossing coloring the discrepancy polynomial in retention bits has all crossing weights as distinct coefficients. Thus three calls find a witnessed violation with probability at least 2^(−k−1). Repeat independently in one wave.

For ordered cuts, hiding a single adjacent interaction forces a certificate at precisely its location. The first-wave counting argument of F64 bounds success by (q+1)/(m−1) for q additional observations in the worst case. The all-prefix schedule attains certainty with m−2. The binary-answer family gives Ω(log m) observations at any wave count.

## Reducing a hypergraph to a linear signal

Try d=2 through k in parallel, analyzing the trial at the true maximum active order d. Color each site independently uniformly from d colors. Leave color one intact. Thin all other colors by independent fair coins, obtaining B_2,…,B_d. For variable S inside color one, compute the alternating sum over subcollections of S,B_2,…,B_d of F on their union, sign (−1)^(d−number chosen). One projection uses ≤2^d calls. This polarization is the standard hidden-hypergraph technique of [Bshouty and Mazzawi, Lemma 2](https://arxiv.org/pdf/1001.0405). The goal here is one verified ordered failure, with no sparsity bound.

Only edges meeting every group survive. In the correct trial each surviving edge hits each color exactly once. Thus the projection is Σ_{i∈S} b_i. A fixed active edge of order d receives distinct colors with probability d!/d^d. Conditional on such a coloring its vertex of color one has a coefficient b_i that is a nonzero multilinear polynomial of degree d−1 in the thinning bits. Its original monomial cannot cancel. Therefore with conditional probability ≥2^(1−d) some b_i is nonzero. Lower interactions are eliminated. Incorrect degree guesses can fail but all proposed receipts are checked.

Give color-one sites independent uniform keys in [0,2^h) where h=ceil(log₂ m). In wave one query projected sums for pools with keys below each power 1,…,2^h. If s coefficients are nonzero, some rate p satisfies 1/2<sp≤1. With probability ≥1/8 that pool contains exactly one such coefficient. Then the smallest nested pool with nonzero sum also isolates one. In wave two query projected sums of its index-bit subsets. The nonzero answers encode its index. Skip missing or invalid suggestions.

## Verifying deterministically in one more wave

For suggested site i and every union Y of a subcollection of B_2,…,B_d, write Y=A∪C with A before i and C after. Request F(A), F(C), F(A+i), F(Y), F(Y+i). Test the three equalities

    F(A+i)=F(A),   F(Y)=F(A)+F(C),   F(Y+i)=F(A+i)+F(C).

Each failure is a measured ordered witness, since F({i})=0. If all hold then F(Y+i)=F(Y). If this happens for every Y, the alternating sum defining b_i vanishes. Thus a nonzero decoded coefficient guarantees a witness despite any cancellations. This improves the probability over an independent final thinning at the cost of up to 5·2^(d−1) final observations. Sol hyper_receipt independently obtained the projection, nested isolation, free-team bound and a randomized final test.

One trial across all guesses succeeds with probability at least (d!/d^d)2^(1−d)/8 for the true maximum d. Use independent simultaneous repetitions for confidence. Each guess uses ≤(2h+1)2^d+5·2^(d−1) calls. For two waves, include in the first wave all bit subpools of every nested pool, then verify the selected candidate. The order is O_k(log² m).

## Evidence

Python 3.13.12, deterministic python3.13 -B verify.py. Exact coloring and thinning probabilities met both bounds on all 62 signed three-site fixtures with nonunit total and log weights in {−1,0,1}. Seeds 650 and 65…70. In 144 three-wave trials on 24 larger systems through eight sites, 91 returned a receipt, with 20264 observation requests including repeated sets. This is illustrative single-trial performance with reused seeds, not a confidence guarantee. Projection equality at the top degree and the final deterministic implication were checked. The separate two-wave scheduling variant follows algebraically. Reservation 179909 including unused corrections under 185000. Manifest fadd19658a1296e356c8cc13b30212663bf0c1ae27bc9fa8c3cbf28ec5b70068. No timings or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next test whether flexible teams retain their one-wave advantage when private randomness is unavailable.
