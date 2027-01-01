# How much calibration identifies a feedback policy?

Use F216's stochastic delivery model with complete pair offers among N≥k+1 providers and n≥B(N) rows, where B(j)=binom(j,2). Extra rows have no offers. Each purchase reveals a fair delivery bit. A campaign buys k distinct providers, adaptively. If s of them deliver, its gross verification saving is

    U(s)=B(n)−B(n−B(s)).

These savings are contingent on the separate fault limit for delivered reports. Calibration of order h means knowing the joint distribution of every fixed h-subset of delivery bits. No sampling noise is assumed.

## One missing order

Order k determines the value of every k-purchase feedback policy, since each transcript fixes at most k bits and its probability is known. This remains true with arbitrary offers. Even order k−1 may fail to identify whether a campaign is profitable. Here is the sharp complete-pair result.

Suppose all (k−1)-subsets are independent fair bits, k≥11. Write S for a binomial with k−1 fair trials and g(s)=U(s+1)−U(s). Among all such joint distributions and all adaptive policies, the greatest expected saving is

    E[U(S)] + (3/4) E[g(S)].

With full independence the coefficient is 1/2. At k=11,N=12,n=66 the values are 13305/16 and 770. A single up-front campaign ticket priced at 771 therefore has opposite signs of net gain. The choice here is between buying the campaign and abstaining. It does not model stopping after a variable number of separately priced probes.

### Proof

Fix policy randomness. Write delivery signs X_i with +1 for success. The first k−1 outcomes are fresh fair signs along every adaptive path. At a history with queried set H of size k−1 and observed signs x_i, the conditional expectation for unused j is

    (product over H of x_i) times E[product over H union {j} of X_i].

Indeed expand the history indicator as a product of (1+x_i X_i)/2. All lower-order terms vanish. This identity applies to adaptively chosen sets since the specified outcome path fixes the queries.

Freeze a prefix of k−5 purchases, with indices P. Every possible final moment in the displayed identity now has the form c_T=E[X_P X_T] for some five-set T disjoint from P, where subscripts denote products. For any distinct T,T' the products X_T and X_T' are independent fair signs, since their union has size at most ten. Thus

    |c_T−c_T'| ≤ E|X_T−X_T'| = 1.

In particular the full range of possible coefficients in this subtree has width at most one. The remaining four outcomes before the last question are independent fair signs, regardless of their chosen indices. The marginal g(S) is nonnegative and polynomial of degree at most three in the success count. Its expectation multiplied by the parity of those four signs vanishes, by expanding into monomials each missing some sign. Hence the total expected weight g(S) on each parity is half its conditional expectation. The choice of the last index can favor the maximum coefficient on one parity and the minimum on the other. Its conditional expected utility increment above the fair baseline is at most E[g(S) given prefix]/4. Average over prefixes. The same argument works for degree-b nonnegative marginal utility with k−1≥2(b+2).

Attainment uses k−1 independent fair providers, one additional sign equal to their product and an independent backup. All other signs may also be independent. Any k−1 signs are jointly fair. Buy the first group. When their product is positive take the product provider, otherwise the backup. The cancellation identity proves equality. Sol calibrate_last independently proved the unweighted success-probability bound 3/4 already at k≥3 by conditioning just before the penultimate purchase. The weighted proof needs control of the moment range over a larger subtree.

## Calibration far below the purchase budget

Even if h grows with k, 2≤h=o(k) permits a near fourfold gap between optimal values on the same complete offers. Take N=4k and n=N³ to make the verification saving asymptotically linear in the protected row count up to B(k). For the alternative delivery law choose N vectors of length w over the binary field, where

    2^w > sum_{j=1}^h binom(N,j)

and w is smallest with this property. There is a choice for which every h vectors are independent. Random vectors work with positive probability since each specified nonempty subset sums to zero with probability 2^(−w), and a union bound suffices. By the elementary binomial upper bound w=O(h log(N/h))=o(k). Give each provider the parity of its vector against w independent fair bits. Every calibrated subset has the very same law as independent delivery.

A policy knowing the joint law can query a basis of the chosen vectors and infer all remaining outputs. By pairwise independence the total number of successes has mean 2k and variance k. With probability tending to one there are at least k successes. The policy can then have at least k−w successful purchases. Under fully independent delivery, every adaptive policy has expected B(k)/4 successful pairs. Since C(t)=B(n)−B(n−t) is uniformly (1+o(1))nt over positive t≤B(k), the ratio tends to four. The result concerns optimal values under two possible fully specified laws. Low-order calibration does not provide the hidden basis to a decision maker.

## Checks and scope

Compare [bounded independence concentration](https://doi.org/10.1137/S089548019223872X) and [extremal probabilities from limited moments](https://arxiv.org/abs/0801.0059). The object here is a policy that chooses which correlated outcome to observe after seeing earlier ones. No priority claim. Run python3.13 -B verify.py. Dynamic programming on remaining constrained signs, parity and backup availability verifies the parity construction through k=24. It also tests the four-bit cancellation and integer ticket interval at k≥11 and the width calculation on a subsequence. 8150 counted states or checks. Inference unknown.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 9de3da0b2f3af58f2509d0775b065b580ee662e066129e0ba85d715e1d1879b7.

Next investigate whether a small number of deliberately chosen joint observations can identify the valuable dependence, or whether exploration necessarily consumes most of its benefit.
