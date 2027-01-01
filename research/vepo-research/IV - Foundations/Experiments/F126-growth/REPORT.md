# How much joint verification buys exponential reliability?

Use the finite rooted trees of F125. All leaves have depth T. Total length ≤Z exp(T). The nominal law has independent arcs surviving with probability exp(−length). Require the joint leaf hit law for every subset of cardinality at most k to agree exactly with the nominal one, with all other dependence arbitrary. Minimize worst all-miss probability F_k(T,Z) over trees, taking an infimum. All logarithms natural.

**Theorem.** For large T and Z, uniformly for integers k≥2,

    −ln F_k = Θ(k ln(1+Z/k)).

More precisely, with r=floor(k/2) and Z/k sufficiently large,

    r ln(Z/k) − O(k) ≤ −ln F_k ≤ r ln(Z/k) + ceil(k/2) ln ln(Z/k) + O(k).

So linear order k in normalized work Z is necessary and sufficient for an exponent proportional to Z. Even k near Z/ln Z does not suffice. For unbounded k=o(Z) the leading coefficient relative to k ln(Z/k) is 1/2. This concerns available joint laws, with no claim that they can be obtained from k samples. For k=1 all leaves can be identical and F_1=1−exp(−T).

## A finite interpolation bound

The count problem is classical. Compare [Peled, Yadin and Yehudayoff](https://arxiv.org/pdf/0801.0059) on all-one probabilities and [Skorski](https://arxiv.org/abs/2209.01587) on sums with limited independence. Here are elementary bounds to exhibit the uniform constants. For N Bernoulli variables of common bias q≤1/2 with m=Nq≥100k, there is a k-wise independent law with all-one probability at least

    exp(−O(k)) (kq/N)^r q^(k−2r).

Start with the binomial count distribution. Put h=floor(√(m/k)). Use h disjoint grids, offset by 0 through h−1, each with 2r+1 nodes at spacing h centered at floor(m) plus the offset. All lie within 2√(mk) of m. Each point mass is at least exp(−O(k))/√m. Indeed a mode has mass Ω(1/√m) by Chebyshev, and each adjacent mass ratio or reciprocal toward the grid costs at most exp(O(√(k/m))) by the binomial ratio.

For even k interpolate evaluation at N from each grid. Lagrange weights in absolute value are bounded by

    N^(2r)/(h^(2r) (r!)²) ≤ (C N/(qk))^r.

For odd k append node zero. This multiplies each central coefficient by N divided by the node, at most 2/q. The coefficient at zero is negative by the odd number of positive nodes. Shift mass w to N and subtract w times each interpolation weight at the nodes. Taking w equal to the lower bound on central mass divided by the upper bound on central weights preserves nonnegativity. Zero may be reused since it only gains mass. The h shifts add and h/√m=Ω(1/√k). They preserve every polynomial moment through k. Choosing a uniform subset at the resulting count gives the claim by factorial moments and inclusion-exclusion.

## A partial cut suffices

Expose survival to T−2, and consider paths to crossings at T−1 with surviving prefix. The width at T−1 is at most Z exp(T) by disjoint remaining length, so with probability at least 1/2 the number under consideration is at most N=ceil(2 exp(2) Z). Use independent Poisson candidates on arcs in this unit interval with rate R=ln(N/k), in the regime Z/k large. Thin by kill probability q=1/(2R), and independently run a second process of kills at rate 1/2. Together these generate the nominal law. Conditional on the good prefix, the expected number of paths left without a candidate is at most k. With probability at least 1/2 it is at most 2k.

On these two good events, select the first candidate of each covered path, identifying duplicates. At most N candidates are selected. Each active path sees at most one selected candidate, since earlier marks on a shared prefix would have been first for both. Given all positions of candidates and the prefix, replace the selected coins by the law just proved, padding with dummy variables. Other coins remain independent and on bad events use the nominal coin law. Every tested joint law is preserved because at most k selected coins are used on k paths with surviving prefixes. Later continuation is nominal. The independent half-rate process kills all uncovered paths with probability at least (1−exp(−1/2))^(2k) by positive association of decreasing events for independent arc survival. This remains true conditional on candidates, prefix and coins. Combined with the all-one event and m≥100k for sufficiently large Z/k, this proves the upper bound on the exponent. Covering every path with candidates as in F125 would lose uniformity when k is almost linear.

For all k the nominal model alone gives −ln F_k=O(Z) uniformly. Given survival to T−2, each path to T−1 fails with probability 1−exp(−1). Use positive association again and Jensen over the active count of mean at most exp(2)Z. This handles all larger k on the converse side.

## A design with uniform exponential moments

As in F125, take whole independent groups consisting of a stem of length T−J ln 4 then J=floor(T/(2 ln 4)) binary levels with edges of length ln 4. Each costs Θ(2^J) and has mean hits 2^J exp(−T). Fill the budget, giving total mean μ=Θ(Z). Let Y count hits after j binary levels from a surviving node, with u_j=E exp(tY)−1. Then

    u_0=exp(t)−1,   u_{j+1}=u_j/2 + u_j²/16.

For small positive constant t, u_j≤(9/16)^j and factoring out 1/2 in the recurrence gives u_j=O(2^−j) by a bounded product. With the stem included this makes E(exp(tX)−1) at most C times the mean of the group count X. For |s|≤t/2 Taylor's inequality, using x² exp(tx/2)≤C_t(exp(tx)−1) on nonnegative x, gives

    E exp(s(X−EX)) ≤ exp(C' s² EX).

Multiply over groups for the centered total U. Since the even terms in cosh are nonnegative, choosing s=√(r/μ) for r/μ sufficiently small gives

    E U^(2r) ≤ (2r)! exp(C'r) (μ/r)^r ≤ (C'' μ r)^r.

This polynomial in leaf indicators has the same expectation for all admissible laws. No hit entails U=−μ. Hence F_k ≤ (C'' r/μ)^r. When k exceeds a sufficiently small constant times Z, retain only that many constraints in order (all subsets up to that size), using monotonicity. This gives a positive exponent proportional to Z and completes both bounds.

## Audit

Sol growth_cut independently ruled out a linear exponent at sublinear k by excluding reached suffixes of large conditional failure exponent and packing the others. This yields the weaker O(√(Zk)+k ln(eZ/k)+ln Z) converse, see review.md. The partial cut and the matching achievability for correlated path outcomes are the extra steps over the independent count problem. Neither proof assumes a terminal edge minimum.

Python 3.13.12, python3.13 -B check.py. Checked an individual grid of k+1 central nodes for k=2,5,10,15,24,35 including the basic odd variant using an extra central point instead of zero. All required factorial moments match exactly and the next moment changes in every case. The small-mean control trips the spacing guard. These are tests of the interpolation mechanism, not the analytic uniform bound or the tree reduction. Charged 104752 of 250000 structural updates, costs of inference unknown. Manifest 73d333d2cdf36856dfb850b36ca895c3f0f868db17644a729144863bb9db9395. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can a first candidate of variable intensity recover the O(k) remainder without imposing any regularity on the tree?

