# Pair agreement sits at a critical order

Saved f02b56e4a97d600e5b633bf9dcc3a19f7404e4862af6f0fe57fb86761e24f1d1, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5c1993aaf586669917f1a24ef859e9d10ac626e10df100735dcc526a333f0d5a.

In F512's independent fleet, estimate the expectation of a product of 2r signs on one task, μ=E θ^r≤p, for fixed integer r≥2. The bound on the population now applies to this higher moment. For 0<ε≤p/8, p≤1/4, 0<δ≤1/4, h≥2r, b≥1, minimax total hard vote budget has order

    [h^{1−2r}+p L^b(1/p)] ln(1/δ)/ε²,

with constants depending on r, L(u)=max(1,ln u), superscripts denoting iteration. The entire outer log in F512 disappears. A scale with signal θ needs order 1/θ weak-signal observations, while a score for that scale only needs selection weight of order θ^r. Their product is summable at zero precisely for r>1 among these integer orders.

## Upper

Use the b-batch gates of F511 at dyadic n through N=2^K, largest power ≤min(h/(r+2),p^{−1/r}). For N<2 use the 2r-sign product, since h is bounded or p bounded away from zero in r-dependent units. Raise threshold from 3 to a=4√r. Select n with probabilities q_n proportional to n^{−r}+D/N, D=L^{b−1}(K). Multiply the difference of independent adjacent gates by the product of r independent U_n=(S_n²−n)/(n(n−1)) bought in the first batch, and divide by q_n. This still telescopes exactly, uses ≤(r+2)N signs and costs O_r(D) on average. Indeed the floor component sums against the worst n(k+1) lengths with k=log₂(N/n). The n^{−r} component sums against O(nD) under nθ≤1/4. Else pay worst length times probability ≤4^r n^r p, adding O_r(pN).

The independent product has second moment O_r(θ^{2r}+n^{−2r}). For nθ≤1/4, gate disagreement is O((n/N)^{2r+1}) by Hoeffding since (a−1/2)²/2≥(2r+1)ln 2. Using q_n≥const_r D/N sums this region to O_r(N^{1−2r}/D). For nθ≥8a² rejection at either gate is O(exp(−nθ/16)) by summing over positive checks. On these and the bounded number of intermediate levels, q_n≥const_r n^{−r} suffices to sum to O_r(θ^r). Average, cap and repeat as in F512. Truncation at p^{−1/r} costs O_r(p), and D≤L^b(1/p) for r≥2.

## Lower

For the feedback term take F512's rare pair proof with just n=2. For small p put weight p 2^{r−1} at θ=1/2 and the rest at zero. Increase that weight by relative factor 6ε/p. These give means p/2 and p/2+3ε. Splitting at T=2u for u=ln(1/p)/8 as in F512 gives per-rule KL at most

    C_r (ε/p)² [p² exp(u) + p c / L^{b−1}(u)]

for a queried task of fair expected cost c≥1. This uses one summand of the F511 survival lemma. Unqueried tapes contribute zero. The endpoint handles larger p. Apply the F512 frozen-tape decomposition and testing bound.

For the deadline assume p h^{2r−1}≤1. As in Sol's independent construction take x_i=iη for i=0,...,r−1, x_r=1, and w_i=1/∏_{j≠i}(x_i−x_j). Interpolation annihilates moments below r and gives one at r. The contributions |w_i|x_i^r below the last node are O_r(η), so fix η small enough for total weighted absolute rth moment ≤5/4. At θ=x_i/h take positive and negative parts of 3εh^r w_i separately, completing each to probability at zero. The masses added are ≥1/2 for sufficiently large h depending on r since εh^r≤h^{1−r}/8. Both moments are ≤15ε/4 and gap 3ε. For bounded h use a fair prior against mass 3ε at one with remainder fair. Its likelihood difference is O_r(ε) on queried paths.

For large h write e_j(t) for the elementary symmetric sum of degree j of the first t signs. Under fair signs the increments are X_t e_{j−1}(t−1). Thus E0 e_1(T∧s)²≤c=E0T, and iterating orthogonality after dropping continuation indicators gives

    E0 e_j(T)² ≤ c binom(h,j−1).

The likelihood at θ on stopped paths is ∑ θ^j e_{2j}(T). The prior difference has coefficients zero below r and bounded by (15/4) ε h^{r−j} thereafter. By the L² triangle inequality its norm is O_r(ε√c h^{r−1/2}) since ∑1/√((2j−1)!) converges. Both densities are ≥1/2. Chi-square and the decomposition give the claimed bound. For h<2r the same moment cancellation gives identical laws even with unlimited tasks for sufficiently small p and ε≤p/8, using the fixed nodes without h scaling.

## Evidence

[Tian, Kong and Valiant](https://arxiv.org/pdf/1709.02707) use binomial moment matching and fixed count identifiability. Here the upper construction and stopped symmetric norm control yield work per measurement at a specific order with unknown task allocation. No priority claim. Python3.13.12 -B offline.py reproduces first.txt, 117795 units per pass, 235590 with replay. Exact interpolation through r=10, signed likelihood energy on boundary stops through r=4, zero below 2r and positive at 2r with full observations. Printed h values are sufficient mass thresholds for this particular construction, not optimal. The small-h signed checks test algebra before completion to priors. Inference unknown. Next produce executable plans that expose the trade between per-task deadlines and feedback.
