# How many matching joint laws change the reliability exponent?

Choose any finite tree of height T and total arc length at most Z exp(T), with all leaves at T. In the nominal model an arc of length d survives independently with probability exp(−d). Require every joint law of up to k leaf hit indicators to agree exactly with this model. Permit arbitrary other dependence. Let F_k(T,Z) be the least worst-case probability of no hit over designs. Put r=floor(k/2) for fixed k≥2.

**Theorem.** Uniformly for large T and Z,

    c_k Z^(−r) (ln Z)^(−ceil(k/2)) ≤ F_k(T,Z) ≤ C_k Z^(−r).

In particular the exponent in Z is exactly r. For designs with a positive constant lower bound on every terminal arc, interpreted after unary suppression, the two bounds have matching order Z^(−r) without logarithms. Constants can depend on that bound. F124 gives the exact leading constant without such a restriction for k=2. For k≥3 an unrestricted order gap remains here.

## A finite count law

For N bits of bias q≤1/2 with Nq→∞ we can realize k-wise independence with all-one mass at least

    δ_k (q/N)^r · (q if k odd else 1).

This follows from the discrete moment method, compare [Peled, Yadin and Yehudayoff](https://arxiv.org/abs/0801.0059). We give the existence argument to keep the parameter range explicit.

Select a count then a uniform subset of that size. Matching its first k moments to a binomial suffices by factorial moments and inclusion-exclusion. In standardized coordinates with center Nq and scale σ=√(Nq(1−q)), the first k binomial moments converge to the Gaussian ones. For example expand products of centered indicators. Singletons disappear, pair partitions give the Gaussian moments, and terms involving fewer than j/2 distinct indices in moment j are O_k((Nq)^−1/2) since absolute centered moments of order at least two are O(q).

Assign the displayed mass w at N, and for odd k also w((1−q)/q)^k at zero. The standardized endpoint distances from the center are A=√(N(1−q)/q) and B=√(Nq/(1−q)). In the odd case the two order-k contributions cancel. For order 2r the contribution of the top endpoint is ≤δ_k, and for odd k that of the lower endpoint is w A^(2r)(A/B)≤δ_k as well. All lower moments cost no more for large Nq and total endpoint mass tends to zero.

The Gaussian vector of first through kth moments is interior to the convex hull of the moment curve of real inputs. A supporting affine functional would give a nonzero nonnegative polynomial of Gaussian expectation zero, impossible for a full-support law. Equivalently first take the closed hull and then a finite simplex or polytope of actual curve points enclosing a neighborhood, by approximation. A finite such neighborhood persists under sufficiently small perturbations of the points. Rounding those bounded inputs to the standardized count lattice perturbs them by o(1), and the endpoints of the available interval diverge. For small fixed δ_k the remaining conditional moments lie in that neighborhood. This constructs an exact law.

## A cut using random candidate failures

A cut across very short arcs can encounter arbitrarily biased variables. Sol unequal_moments found a useful obstruction for odd k=2r+1. Take N unbiased bits and one bit with success 1−1/N. Conditional on failure of the last bit the others are still 2r-wise independent. Summing the orthonormal sign monomials on subsets through size r gives a variable of second moment D=Σ_{j≤r} binom(N,j) and absolute value D at the all-zero input (choose signs positive there). Thus all-zero probability is at most 1/(ND). A bound of order (Σ inverse failure probabilities)^−r cannot hold for arbitrary such cuts.

Instead expose the nominal process up to depth T−2. The width at T−1 is at most Z exp(T), since every crossing has at least one further unit of disjoint arc length. Use one representative per crossing, taking the outgoing side at any vertex. Keep those whose path to T−2 survived. Their expected count is at most exp(2)Z. Hence with probability at least one half the count is at most N=ceil(2 exp(2)Z).

On the unit slab to T−1 generate independent Poisson marks on every arc with intensity R=ln(2N). If all marks independently kill their path with probability q=1/R, this is just the nominal survival law by thinning. On the small-count event, with conditional probability at least one half every kept path has a mark, by a union bound. In this case select the **first** mark on each kept path, identifying duplicates. Use the k-wise independent count law on their kill indicators, padding to N with dummy variables. All unselected marks use independent coins. Outside these favorable events use the nominal law. Continue with ordinary independent survival below the slab.

Conditional on the revealed prefix and mark positions, any k terminal paths with surviving prefixes encounter at most k distinct selected marks in total. Each can encounter only its own first selected mark, since if another path selected a later shared mark the earlier mark would also be on that path. Previously failed paths are identically unsuccessful. Thus every required leaf law remains unchanged. Killing all selected marks prevents every hit, giving the lower bound. Crucially the count is controlled by width times probability of reaching the slab, even when T grows arbitrarily fast.

If terminal lengths are at least d₀>0, use a final portion of length min(d₀,1) on each leaf path instead. Expose all earlier outcomes, then couple the O(Z) remaining kills of fixed bias on the favorable count event. If the kill bias exceeds 1/2 use the count law first at 1/2 then independent additional kills. This removes the logarithmic loss.

## A robust design

Take independent starts of balanced groups with J=floor(T/(2 ln 4)) binary levels of edge length ln 4 above the leaves and initial stem T−J ln 4. Work per group is O(2^J) and leaves per group are 2^J. The nominal total expected hit count μ is Θ(Z) by fitting whole groups. For a larger required terminal minimum use a fixed step l≥max(ln 4,d₀) and J=floor(T/(2l)).

Under nominal independence let Y_j count hits after j binary levels conditional on a sound start. Then E Y_j^h=O_h((2 exp(−l))^j) for every fixed h≥1. For h=1 equality holds, and the two-child expansion for higher moments has leading term 2 exp(−l) times the previous hth moment plus O_h((2 exp(−l))^(2(j−1))) by induction on h. Sum the geometric recursion. Including the stem, every group moment through order 2r is O_k of its mean. Expand the centered total's 2rth moment across independent groups. Each surviving term uses at most r distinct groups and is bounded by a constant times the product of their means, giving O_k(μ^r) for large μ.

The same total moment holds for every admissible law, as it is a polynomial of degree at most k in binary leaf indicators. On all-miss it contributes μ^(2r). This proves the upper bound.

## Evidence and scope

Python 3.13.12, python3.13 -B verify.py. For N=65536 and q=1/16, solved finite moment systems at orders 3 to 7 with exact rational arithmetic. Each matched every required factorial moment with nonnegative masses on k+1 central lattice points plus the endpoints used above. This checks the count construction only. Charged 33984 under 180000. Inference costs unknown. Manifest b3a8fe51987de6419d1a2f2bba2d966c67fa103b946a42e01bd04a88a50e4c02. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Compared with the independent-bit extremal problem above, the additional step is an adversarial coupling that preserves the specified correlated leaf laws on arbitrary trees. No marginal assertions about uninspected internal states are needed. Can the logarithmic price of forcing one candidate mark onto every path be eliminated?
