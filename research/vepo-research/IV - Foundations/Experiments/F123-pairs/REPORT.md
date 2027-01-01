# If every pair of implementations looks right

A finite rooted tree has leaves all at depth T, total arc length C≤Z exp(T), and no check fee. The only constraints on the law of the observed hit bits X_i are

    P(X_i=1)=p=exp(−T),    P(X_i=X_j=1)=p² exp(d_ij),

where d_ij is depth of their last common ancestor. These are exactly the one- and two-leaf laws of independent arc survival. Internal indicators are neither observed nor constrained. Let F(T,Z) be the infimum over trees of the largest admissible probability of no hit.

**Theorem.** For fixed Z>0,

    1/(2+Z) ≤ liminf F(T,Z) ≤ limsup F(T,Z) ≤ 1/(1+λZ)

as T→∞. Here λ≈0.241467 is specified below. In particular the optimal robust failure is of order 1/Z at large Z. With the full independent arc model the optimum tends to exp(−κZ), κ≈0.306335, by F107 and F108. With just the single marginals, all outcomes can agree and worst-case failure is 1−p.

The coefficient λ is **sharp for the linear second-moment method** with nonnegative leaf weights. This distinction matters. The theorem leaves a factor of about 4.14 between high-work constants for arbitrary joint laws.

## A law with many simultaneous misses

Choose a random depth U with cumulative distribution p(exp(d)−1)/(1−p) on [0,T]. Split the leaves into blocks by the arcs crossing that depth. Assign one bit to each block, with the bits exchangeable and pairwise independent at bias p conditional on the cut. Every leaf inherits its block's bit. A pair has joint probability p²+(p−p²)P(U≤d_ij)=p² exp(d_ij), including any deterministic ties.

For n blocks let μ=np, R=(n−1)p and k=max(1,ceil R). Choose the total count S of positive blocks by

    P(S=k)=μ(k−R)/k,     P(S=k+1)=μ(1+R−k)/(k+1),

using zero otherwise, then choose a uniform subset of that count. The two factorial moments are μ and μR, as required. This is the adjacent-count extremal construction for the first two moments, related to [Dawson and Sankoff](https://doi.org/10.1090/S0002-9939-1967-0211424-0) and [Ramachandra and Natarajan](https://epubs.siam.org/doi/full/10.1137/21M1408294). For p≤1/2 the remaining probability has numerator k+(k−R)²−p(2k−R) over denominator k(k+1), hence is at least (1−2p)/(2+μ). The count never exceeds n. The density of U is bounded by 1/(1−p), and the width integrates to C. Thus E μ≤Z/(1−p). Jensen proves the lower bound.

Sol pair_upper caught a missing qualification in the initial uniform prediction. A star of floor(Z exp(T)/T) leaves at small T forces no-hit probability ≤2T²/Z by its count variance. T=1/Z refutes a height-uniform lower constant. We take the long-target limit first.

## Best linear second moment

For nonnegative weights w define B=Σw_i and E=Var(Σw_i X_i)/p. Resolve forks into binary joins allowing zero lengths. At a merge with remaining height h put x,y equal to the two subtree weight sums. Then

    E = Σ w_i² + Σ_forks 2xy exp(−h) − p B².

For B>0 the squared signal-to-noise ratio is pB²/E. By Cauchy on the event of a hit, no-hit probability is at most 1/(1+pB²/E). We prove

    exp(T) sup_{trees,w} (p B²/E)/C → λ.

No constraint C≤Z/p is needed here. By scaling weights the problem is equivalently to maximize (2B−E)/C, with optimum scaling B=E. For any fixed finite tree the variance is positive for nonzero nonnegative weights at T>0, by the independent arc realization.

Let a be the unique solution in (1/2,2/3) of

    ln(8a/(1−a))=1/(1−a),      λ=a(1−a).

The difference decreases strictly and changes sign. Put Q(u)=2u−u² and L(u)=λ[1+ln(8u²/λ)], which agree at a. Define φ=Q up to a, L thereafter. Then Q≤φ and

    φ(x)+φ(y)−φ(x+y) ≤ g(2xy),
    g(z)=min_{h≥0} (λh+z exp(−h)).

Here g(z)=z up to λ and λ[1+ln(z/λ)] above. Sol variance_upper proved the inequality as follows.

* For x,y≥a the difference of the two sides is λ ln(4xy/(x+y)²)≤0.
* For 0<x≤a≤y this difference is Q(x)+2λ ln(y/(x+y))−g(2xy). Its derivative in y is 2x[λ/(y(x+y))−1] if 2xy≤λ, and λ(x−y)/(y(x+y)) otherwise. Both are nonpositive. Reduce to y=a. At x=0 there is equality.
* For x,y≤a with fixed sum u the difference equals Q(u)−φ(u)+2xy−g(2xy). It is maximized at x=y=u/2. If u≤√(2λ) the last two terms cancel. Otherwise u>a and the difference there is 2(Q−L)(u/2). On [√(λ/2),a] its maximum is at an endpoint since (Q−L)′(v)=−2(v−a)(v−(1−a))/v. The right endpoint gives zero and the left is covered by the preceding small-u case. The same derivative verifies Q≤φ.

Telescope and use C=T+Σ h over forks. This gives

    2B−E ≤ λ(C−T)+φ(B)+pB².

For the upper bound, first reduce to trees of cost ≤exp(T/2)+2T. Charge each arc to its first descendant in depth-first order. Close a block of consecutive leaves when charges reach exp(T/2), permitting a final smaller block. Restore each block's path to the root, duplicating earlier arcs only on its first path, at most T per boundary. Total duplicated cost is at most CT exp(−T/2). Ignore positive cross-block covariances. The sum of the block objectives can only increase, so an upper bound on the small-block ratio suffices with a vanishing multiplicative correction.

Inside a block rescale to B=E unless it has zero weight. On each arc at remaining height h integrate exp(−h) times squared descendant mass. The sum is E by telescoping over shared paths. Integrating exp(−h/2) times descendant mass yields 2(1−√p)B. Thus by Cauchy, B≤C/[4(1−√p)²] at that scaling. Consequently pB²=O(1) and φ(B)≤λT+O(1) using the cost cap. Since C≥T, this proves the asserted upper estimate.

## Construction

Take k=2^J leaves of mass a each, merging in balanced pairs with heights

    h_i=ln(2a²/λ)+i ln 4,     i=0,...,J−1.

Use J=floor(T/(3 ln 2)). All heights are positive and below T eventually. Average work per leaf tends to ln(8a²/λ)=1/(1−a). With unit weights, E/k=1+Σ 2^i exp(−h_i)−pk tends to 1/a. Hence the ratio tends to λ. Repeat whole groups independently from the root until exhausting the budget up to o(exp(T)). Here independence of the generated design means only that distinct starts have zero stipulated covariance. Variance and expectation add under every allowed law. This proves the robust upper bound.

## Scope and replay

[Lyons and Peres, chapter 5](https://rdlyons.pages.iu.edu/prbtree/book_pb.pdf#page=170) relate percolation and effective conductance. The weighted variance just used is an electrical energy of the same kind. Here topology and lengths are optimized for a fixed cost while allowing higher-order dependence, and the adverse law has an explicit random-cut realization. No general tightness claim for the second-moment inequality.

Python 3.13.12, python3.13 -B verify.py. Exact rational count laws for four biases and widths from one through 599. Numerical potential sweep on a 220-point grid, and direct balanced-tree formulas through 64 fork levels. The normalized ratio reached 0.2414669987557. Charged 32048 under 180000. Inference costs unknown. Manifest 827c4a7cce57620f1ce3f3688a596b46547b22ad9b7a5522da065854270c9cd4. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can adversarial joint laws also attain the leading constant in the second-moment bound, at least for highly replicated architectures?
