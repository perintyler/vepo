# How the cost of coupling checkpoint depths accumulates over waves

Work in the F116 independent arc model with m fixed verification waves. Each new extension costs its length and independently survives with probability exp(−length). In each wave preplan arbitrary branching and pay τ>0 per checked point. See all results simultaneously, starting the next wave from the deepest certified success, retaining the previous state if no check hits. Unresolved work is discarded. The cost on any history is at most B. Seek certified progress T. The same bounds apply if only leaves may be checked.

Write

    z=(κ_τ B/m)^m exp(−T),     t=(m! z)^(1/m),     λ=exp(−t),
    V_m(z)=1−λ Σ_{i=0}^{m−1} t^i/i!.

κ_τ is the F108 constant for one final target. Let J(θ) denote the F115 minimum coupling cost per leaf in the limit of exponential marks of mean θ. Put

    D(θ)=ln 4+θ−J(θ),      A_m=Σ_{j=2}^m D((j−1)/j),      A₁=0.

**Theorem.** With z fixed positive, T→∞ first and then τ→∞, optimal success equals

    V_m(z) + λ z A_m/τ + o_m(1/τ).

This holds for both inner limsup and liminf and uniformly on compact subintervals of z>0. A separate target per independent component gives only V_m(z) by the F112 proof with κ_τ. Equal cost shares per wave suffice for both displayed orders. The first-order gains add, although the best distribution of targets changes with the remaining number of waves.

**Work interpretation.** For a target success probability strictly between zero and one write z₀ for its inverse under V_m. Since V_m′(z)=λ, the required work is

    m z₀^(1/m) exp(T/m) / κ_τ · [1−A_m/(mτ)+o_m(1/τ)]

in the same asymptotic sense. As m then increases the fractional correction coefficient A_m/m tends to D(1) with error O((1+ln m)/m). Indeed J(θ) is nondecreasing and 1-Lipschitz for positive θ. Couple by scaling a common unit exponential sample. In any tree an increase Δ in scale raises log weight at a fork by at most Δ times the largest minimum across it. Summing those maxima is bounded by the sum of the sample marks by the threshold count in F115. Thus D is nondecreasing and 1-Lipschitz as well. F115's bounds show D(1)≥D(1/2)>0. The computable approximation extends to every fixed θ by the same clipping argument. The leading factor z₀^(1/m) tends to e since the Gamma quantile t is asymptotic to m by concentration of the sum of m unit exponentials, and by Stirling. No simultaneous growing-m assertion is needed.

## Proof strategy and a uniform bound

The base m=1 is F108. For m≥2 and first spend C define

    β=(κ_τ(B−C)/(m−1))^(m−1) exp(−T).

Then κ_τ βC≤z by AM-GM, with equality at C=B/m. If first progress is d, the normalized continuation budget is exactly u=β exp(d). A bounded residual depth L or less has probability at most (B/τ)exp(L−T)=o_T(1) at fixed τ,z by the union bound. If C=B success vanishes. Otherwise β→0. Starting from a less advanced certified point confers no advantage, because a target can be shortened by truncation.

First prove at fixed m a crude uniform envelope. At every fixed z>0, both limiting probabilities differ from V_m(z) by at most c_m/τ for large τ, with c_m independent of z. As Sol continuation_tail observed, this pointwise statement also gives a uniform inner error for all continuation budgets once residual depth is large. At fixed τ, use a finite grid in the range of V_m, monotonicity in budget, and the bounds zero and one at the tails. The interpolation error is arbitrarily small. Thus in the induction step we may replace the actual continuation by V_(m−1) within c_(m−1)/τ in the inner limit, even for outcome-dependent budgets. The lower envelope follows from the single-depth menus of F112 using F108.

For the upper envelope write r(u)=((m−1)!u)^(1/(m−1)). The continuation derivative is exp(−r(u)). The ideal exponent tail H₀(u)=(t−r(u))_+ has integral z. Its endpoint is U=t^(m−1)/(m−1)!. The slope at H₀ of the utility integrand exp(−r)(1−exp(−H)) is

    w₀(u)=min(exp(−r(u)),λ),     ∫w₀=λ Σ_{i=0}^{m−1} t^i/i!.

The integral follows by parts or the integer Gamma tail. Let M=2∫w₀/λ and use the reduced slope w=min(exp(−r),λ[1−ln(M/u)/τ]_+). The proof of F114 bounds the increase in tangent intercept by λ(t+1) M/τ. It uses only H₀≤t, the cutoff w₀≤λ, and ∫₀^M ln(M/u)du=M. The constant is bounded uniformly over t since M is a polynomial for fixed m.

For clarity, this tilt charges for generation even at very low target coordinates. Separate checks above M, each contributing at most λβ/2 to the slope integral up to errors vanishing with β. For the rest ignore coordinates below M exp(−τ), where w vanishes, and sort deepest first. If a path adds length l to earlier paths, its conditional overlap with an earlier path sharing the longest prefix is at least exp(−l)u/M at coordinate u. Submodularity of negative log failure as in F114 gives a contribution per paid cost at most

    λβ (1−exp(−v))/(τ+v),        v=l+ln(M/u),

up to vanishing summed errors. Maximize over v≥0 to obtain λβ/(τ+s+1) with exp(s)=τ+s+1 at the positive solution. This also covers the large targets by price alone for sufficiently large τ. The baseline at coordinate β lies below cutoff in the inner limit. Hence the excess at this step is at most

    λ(t+1) M/τ + λ z [1/(κ_τ(τ+s+1))−1].

This is O_m(1/τ) uniformly in z, since λz is bounded and 1/κ_τ=τ+ln τ+ln 4+1+o(1). This closes the envelope induction.

## The first-wave correction on a compact z interval

For fixed z the first-step optimization with continuation V_(m−1) is exactly the problem in F116 with the following replacements. We give the details relevant to uniformity and to the singular target density near zero.

Take first-wave plans within O_m(1/τ) of V_m(z) in this objective. Such plans suffice even for the full optimization by the uniform envelope. Discard points below τ^−3 for the estimate, and count n checks between that and M. Call all larger checks high. With H the actual retained exponent tail, the tangent gap at H₀ is nonnegative, with integrated intercept V_m(z)−λz. Integrating each exponent increment against w₀ costs at most λβ for middle checks and λβ/2 for high checks to first order in β. A middle check i at coordinate x_i actually gives at most λβ(1−α_i), with α_i the relative conditional hit deficit after earlier, deeper checks as in F116. Remainders vanish in the inner limit. Thus, using βC≤z/κ_τ,

    |βn−z| + β times high count + β Σ_mid α_i + integrated gap
       = O_m(ln τ/τ).

All constants here and below may depend on the compact z interval. On [0,M] the integrand's curvature near H₀ and the slope of its gap at infinity are bounded away from zero. The full tail on this interval therefore differs from H₀ in L¹ by O_m(√(ln τ/τ)), even after restoring lost intensities to middle checks and dropping high checks. In particular the actual first advance in normalized coordinates converges in law to a variable Y with P(Y≤u)=exp(−H₀(u)) for u>0, including a possible atom at zero. The convergence follows by monotonicity at continuity points. Dropped small points tend to zero.

The target count distribution is forced to be u(−H₀′(u))du/z on (0,U). Indeed the integration identity in F116 replaces a test function f on the empirical coordinates by (uf)′ against the additive intensity tail. For the log test use a cutoff at τ^−3, giving a derivative bound O_m(ln τ) and vanishing integrated error. In terms of r this probability measure is m r^(m−1) dr/t^m on (0,t). The marks ln(U/u)=(m−1)ln(t/r) therefore have exponential law with mean θ=(m−1)/m. The negative parts from the empirical upper tail have mean O_m(√(ln τ/τ)), and the clipped marks converge in first Wasserstein distance. All assertions persist along subsequences with z varying toward a positive limit.

Apply the small-piece inequality of F116. It uses only the deficit bound, middle coordinate range and convergence of the clipped marks with negligible negative part. Specifically, remove relative deficits above τ^−1/2, partition into groups of order ln²τ, linearize overlaps within groups by conditional inclusion and exclusion, then price each fork of weight K=Σ 1/max(x_i,x_j) at 1+ln(τK) after optimizing depth. The mean leaf log is ln U−θ and the minimum mean fork log tends to J(θ)−ln U. With G total generation length this gives

    G+τΣ_mid α_i ≥ n[ln τ+1+J(θ)−θ−o(1)].

Consequently the tangent argument bounds the first-stage excess by λz D(θ)/τ+o(1/τ).

For attainment put C=B/m and take a=U τ^−p with p=m/(m+1). Use the F116 group construction with size ceil(ln²τ) and quantile phases now chosen for the density proportional to u(−H₀′(u)) on [a,U]. Explicitly, putting q=1/θ, the coordinate at quantile v is (a^q+(U^q−a^q)v)^(1/q). The phase-averaged target count law matches this exactly, and individual finite-group empirical log marks converge uniformly in phase because their range is O_m(ln τ). Fork coordinates 1/(τ K) lie between a/(τ n_g²) and U/τ for group size n_g. They fit above the connector coordinate U/(τ² n_g²) and below all tips. Other groups contribute o(1/τ) relative hit loss per leaf by the binary prefix estimate since p<1. Average work per leaf is τ+ln τ+J(θ)−θ+o(1).

The additive intensity density is a scalar multiple of −H₀′ restricted to [a,U]. Its scalar differs from one by O_m(1/τ) since the missing count fraction is (a/U)^q=o(1/τ). The cutoff of H₀ at a contributes squared integrated error O_m(a^(1+2/(m−1)))=o(1/τ), a condition that requires care for many waves. The remaining collision correction has integral at most βn(1/τ+o(1/τ)) and vanishing supremum by F116. The tail lower bound thus has area at least z(1+D(θ)/τ+o(1/τ)) and squared error o(1/τ). On [0,U] the derivative at H₀ is λ and the second derivative is bounded by one. This attains the asserted first-stage coefficient and the limiting law Y, with finite independent mixtures taken to arbitrary precision before the outer limit.

## How continuation gains propagate

The inductive compact-interval expansion for the next waves can be integrated under any competitive first-wave law. On a fixed compact interval of positive continuation coordinates use uniformity of the expansion. Outside use the uniform crude envelope c_(m−1)/τ above, together with the following refinement near zero. The limiting Y has an atom there, so bounded error alone would not suffice.

In fact the envelope proof gives vanishing scaled error as z↓0. At a single step replace the intercept bound λ(t+1)M/τ by

    λ[(t+1) ∫₀^U ln(M/u)du + ∫_U^M ln(M/u) 1{w<w₀}du]/τ.

The first integral tends to zero. For the second, at each fixed u>0 the indicator tends to zero as t→0 and τ→∞ since exp(−r(u))<1. Dominated convergence applies on bounded M. The other term is O_m(λz/τ). To pass this refinement through the induction, observe E[β exp D]≤β+κ_τ βC/(τκ_τ)≤β+z/(τκ_τ) by the union bound over paid checks. Thus when z tends to zero the next coordinate tends to zero in probability. The refined envelope at small coordinates and the crude one elsewhere suffice. Start with zero error for one wave. This proof is in successive limits, using the finite-grid monotonicity argument on each small interval at fixed τ to handle outcome-dependent coordinates. At large coordinates the crude envelope and tightness suffice, as Y has bounded support. At each step the same argument applies to inner limsup and liminf.

It follows that the continuation coefficient is A_(m−1) times E[Y exp(−r(Y))]. For 0<r<t the law of r(Y) has density exp(r−t), and the atom at zero contributes nothing. Therefore

    E[Y exp(−r(Y))] = λ ∫₀^t r^(m−1)/(m−1)! dr = λz.

Combining this with the first-step coefficient yields exactly A_m. Uniformity on compact z intervals follows by the same proof along any converging sequence there. At fixed τ one may also pass from estimates on a finite grid to inner envelopes at nearby z using monotonicity and the continuity of the displayed comparison curves, with grid interpolation error smaller than τ^−2. This completes the induction.

## Evidence and scope

Python 3.13.12, python3.13 -B verify.py. Finite menus using exact mean targets in equal r intervals, with rounded probability arithmetic, checked transfer of the continuation coefficient and mark mean at the median probability through 64 waves and in both tails through ten waves. At 64 waves the ratio to the predicted coefficient was 1.0012254 for 32 targets and 1.0000004 for 2048 targets. The latter menu had mean log mark 0.98442 versus 63/64. This tests the limit identities only. No finite-mesh proof of the asymptotics or uniform growing-wave guarantee follows from these checks. Charged 70262 under 180000. Inference costs unknown. Manifest a174389789d709afc3e737b088f77b11361009f32ef74e198615f8d57de58fae. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Stochastic packing with probing](https://www.sciencedirect.com/science/article/pii/S030439751400824X) compares adaptive and nonadaptive probing policies. The present recursion optimizes a distribution of target depths and a coupling of their generated prefixes with irreversible inherited failures. No priority or empirical fit claim. What happens when the number of opportunities for verification grows proportionally to the required progress?
