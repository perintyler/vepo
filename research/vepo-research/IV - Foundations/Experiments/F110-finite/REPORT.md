# Exact finite reduction of independent development trees

Start from a free root. Each new arc costs its length and independently survives with probability exp(−length). All terminal paths have length T>0. Check every leaf for an additional τ≥0 per leaf. Any path surviving all its arcs succeeds. Choose a finite tree before seeing outcomes. Write W=−ln P(no path succeeds) and C for total cost including checks.

**Theorem.** For every T and τ the supremum of W/C is attained. An optimal component with a positive initial arc, after contracting zero arcs and suppressing unary vertices, is a single path or a complete binary tree with synchronous fork levels. Independent components take a weighted average. For J≥1 fork levels set k=2^J and choose b>1. The only lengths needed, from terminal arcs upward, are

    ℓ₀=ln b,     ℓ_i=ln(4−4/(2^i b)) for 1≤i<J,     stem=T−Σℓ_i>0.

Thus J<1+T/ln 2, with at most one strict interior local maximum per level count. A scalar search below computes the exact variational optimum to arbitrary precision. A fixed joint budget or a fixed number of leaves can break this argument. Each replacement may change leaf count. There is no independence assumption on the success of leaves sharing arcs.

## Existence and local identities

Use the capped optimization and stationary identities in F107. For completeness, at leaf cap n, compactness of the time simplices over finitely many topologies gives attainment. Failure stays strictly positive, since all positive-length arcs may fail simultaneously. Contract zero lengths and remove duplicate leaves. At the free root retain a best positive-stem component. At A=C/W for this optimizer the surplus AW−C has maximum zero under the cap.

At a point with local negative log failure w set λ equal to the derivative of AW with respect to w. It starts at A, passes unchanged into each child, and decreases along arcs. Prepending length t applies −ln(1−exp(−t)(1−exp(−w))). Differentiation shows a=λ(exp(w)−1) is constant per arc, and length equals ln((λ_start+a)/(λ_end+a)), where λ_end=0 at a tip. Use b=1+a for the arc mass.

Moving a fork of degree d later gives a_parent−Σ a_i=d−1, so b adds. Grouping just two children infinitesimally later gives surplus derivative 1−a_i a_j/λ≤0. Since 1+a_parent/λ=Π(1+a_i/λ), the pair terms give d−1≥d(d−1)/2. Hence d=2 and λ=a₁a₂. A fork with child masses b₁,b₂ has child success probabilities 1/b₂ and 1/b₁. The first child arc has length exponent

    exp(length)=a₁ b₂/(a₁+D),

where D=0 at a terminal, and D is the product of the two grandchild a values otherwise. In the latter case a₁>1 and D≤(a₁−1)²/4.

As Sol finite_cap observed, A≤A₁=(T+τ)/(−ln(1−exp(−T))) by comparison with a single path. At the top fork each child a is at most max(A₁,exp(T)−1). An internal sibling has a>1 and their product is ≤A₁. A terminal sibling has length ln(1+a)≤T. Since b adds and terminal b>1, the leaf count is at most 2+2 max(A₁,exp(T)−1), independent of the cap. This proves attainment. Take A for the unrestricted optimum from now on.

## Symmetry away from the root

Suppose a highest unequal fork has b₁<b₂ and x=1/b₂<y=1/b₁. If it is below another fork, its incoming mass B=b₁+b₂ has a sibling of equal mass. The exponentiated incoming length is B(B−1)/(b₁b₂)>y/x. Exponentiated first child length exceeds y/x as well, since a₁ b₁>a₁+D by the bound above.

In one replacement duplicate child one independently and delay this fork by ln(y/x), keeping all other times. In the other duplicate child two and advance this fork by ln(y/x). Costs average to the original cost. Pulling success back through the original stem, the two effective probabilities in units of its survival are 2x−xy and 2y−xy. Their average is x+y−xy. Overall success depends affinely on this quantity with strictly positive slope. Negative log failure is strictly convex in success, so one replacement has positive surplus. This contradicts optimality.

## Symmetry at the root

It remains to exclude an unequal first fork. First b₁≥2. Otherwise child one is terminal. Removing it saves at least ln b₂. The loss in AW is at most a₁ by the upper tangent estimate for the decrease of a convex function of x (the derivative times x equals a₁). Hence ln b₂≤a₁<1. The two children cannot both be terminal, as their lengths would differ. Thus the second child has two terminal children since b₂<e<3. These must have equal mass b₂/2. Equating exponentials of remaining heights gives b₂=2(b₂−1)b₁/b₂ by the arc formula, or b₁=b₂²/[2(b₂−1)]≥2, a contradiction.

Write r=exp(depth of first fork)>1, u=x/r and v=y/r for the two probabilities after independent extension to ground. A>a₁a₂≥1 by the positive initial arc. Relative to those independent extensions, sharing an initial arc of length ln k gives surplus gain

    ln k−A ln(1+(k−1)w),       w=odds(u) odds(v),    odds(u)=u/(1−u).

This follows by comparing the new failure 1−u−v+kuv to (1−u)(1−v), with ln k of work saved. Maximizing for k≥1 gives k=max(1,(1−w)/((A−1)w)). The resulting gain is zero at w≥1/A and otherwise a constant minus ln w minus (A−1)ln(1−w). It is convex in ln w, strictly so on the active branch, joining with derivative zero. The current optimum is interior at k=r by stationarity.

For two copies of the larger child the maximizing k is at most r, hence feasible. For two copies of the smaller child the maximizing k′ exceeds r. The stationarity equation (A−1)xy=r−x−y gives

    k′u=(r−2x)y/(r−x−y) ≤ y/(1−y) ≤ 4y(1−y).

The first inequality uses r>1 and y≤1/2. This probability fits in the available first child arc. At its endpoint the attainable conditional success is one for a terminal, or a₁/(a₁+D)≥4y(1−y) otherwise. Thus the independent baseline surpluses of the two duplicate constructions average to the original independent baseline, and strict convexity across the midpoint ln w gives strictly larger mean sharing gain. This excludes an unequal first fork. Sol swap_audit independently checked both replacements including the feasibility inequalities.

## All levels agree

When siblings have the same b, their outgoing arcs begin with λ=(b−1)². A child with j complete fork levels below it has exponentiated remaining height

    b Π_{i=0}^{j−1} 2(1−2^i/b).

This follows by multiplying the arc ratios, with empty product at a terminal. It increases strictly in j among feasible counts since b>2^j. Induct from the tips. Two already complete child subtrees of equal mass must have the same number of levels by their equal heights, and equal times by the arc formula. This gives precisely the displayed lengths.

## Scalar search

For fixed J use the closed b interval from 1 through the unique zero-stem value whenever the stem is positive at 1. Degenerate endpoints are feasible after contraction or independent splitting with at least the stated rate. Define

    P=Π_{i=1}^{J−1}(1−1/(2^i b)),       A(b)=exp(T)b/P−kb+1,
    C=T+kτ+Σ_{i=0}^{J−1}(k/2^i−1)ℓ_i,      W=ln(1+(kb−1)/A(b)).

The choice of A(b) makes every fork stationary for A(b)W−C by the same length ratios, starting at the tips with mass b. It need not equal C/W. It gives C′=A(b)W′ by differentiating in the fork times with this multiplier held fixed, and W′>0 since C′>0. Thus the rate derivative has sign opposite H=A(b)W−C, with H′=A′W. The function A(b) is convex by expanding b/P as a positive sum of a linear term, a constant and nonnegative inverse powers. For J≥2 convexity is strict. Hence only an increasing crossing of zero by H can give a strict interior maximum. Bisect the stem, derivative and H in turn, checking endpoints and the single path. If J=1 and exp(T)=2 the derivative of A vanishes identically, but H=ln(2b)−ln(2b)−2τ=−2τ, so endpoints suffice even for a flat interval. Numerical ties need not identify a unique shape.

## Evidence and limits

Python 3.13.12, python3.13 -B verify.py. The direct probability recursion checks the formulas. A separate F106 dynamic program allowed arbitrary uneven trees with an eight-stage mesh and 38 budget ticks, charging integer check ticks on leaves. In eight cases through T=8 its rounded rate never exceeded the continuous search beyond tolerance. At T=2 changing τ from zero to one reduced the selected check count per component from four to two. At T=0.25 the script reports two coincident tips b=1 tied with a single path, which contract to one. This is a construction and lower-bound comparison, not a numerical optimality certificate. Charged 60216 under 180000. Unknown inference costs. Manifest 418625ec9309ac88488aefaf43ca0b8d9c7c597e8720883dc73d05a98225b228. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Lyons and Peres, chapter 5](https://rdlyons.pages.iu.edu/prbtree/book_pb.pdf#page=170) relate tree percolation probabilities to conductance. [The GFB Tree and Tree Imbalance Indices](https://arxiv.org/pdf/2502.12854) studies topology for functionals of subtree counts. The result here optimizes probability and lengths jointly at finite height, with free independent starts and a price per terminal check. No absolute priority or field performance claim. How can immutable saved stages support a finite resource planner, and how much is lost on a compulsory discrete mesh?
