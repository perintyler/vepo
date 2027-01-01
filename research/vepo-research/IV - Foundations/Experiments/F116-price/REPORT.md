# Exact first-order price of sharing across checkpoint depths

Work in the two-wave model of F114. Each arc of length d survives with probability exp(−d), independently of all others. A point is sound if all its ancestors and the point itself survive. Work is total length plus τ per check. A wave is fixed before any of its checks are observed. Only verified successes can be reused in the next wave. Achieve progress T at total work ≤B on every outcome. Write

    z=(κ_τ B/2)² exp(−T),     t=√(2z),     λ=exp(−t).

Here κ_τ is the large-height rate constant at terminal price τ, from F108, so

    1/κ_τ=τ+ln τ+ln 4+1+o(1).

Keep z>0 fixed. Send T to infinity first, then τ to infinity. The best probability when each independent component must have a single target depth tends at fixed τ to V₂(z)=1−(1+t)λ by F114.

**Theorem.** When arbitrary checkpoint depths can share prefixes within wave one, the optimal probability is

    V₂(z) + λ z (ln 4+1/2−J)/τ + o(1/τ).

This expansion applies both to liminf and limsup in T. The same result holds if checks must be on leaves. J is the computable mark coupling constant of F115. Thus the coefficient in units of λz is approximately between 0.294 and 0.430 by the explicit bounds there. The mixed-depth gain has a universal coefficient because optimal checkpoint coordinates, when sampled by number of checks, have a forced distribution after scaling. Their most efficient coupling into small trees determines the coefficient.

## Conventions and reduction

In wave one let C be work and D the deepest verified success, zero if none. Set β=κ_τ(B−C)exp(−T), so βC≤z/κ_τ. The continuation success is bounded above in expectation by E V(β exp D)+o_T(1), where V(u)=1−exp(−u). This is the uniform F114 reduction using the terminal rate and E exp D≤1+C for early completion. It suffices to advance from the deepest sound point, since new extensions are independent and a shorter target can be obtained by truncation. The bound applies to each deterministic first-wave plan. Randomization cannot improve the optimum. Ignore C=B, for which success vanishes in this limit.

Write x_i=β exp(d_i) for checks at depths d_i. At fixed τ we can take β as small as needed before the second limit. All subsequent asymptotics suppress errors vanishing in this inner limit. Formally choose T along any diagonal approximating either inner extremum to o(1/τ), large enough that the finitely specified fixed-τ error bounds below also have this precision.

## Tangency forces the distribution

Set a=τ^−3 and M=t+2. Drop x_i<a at utility loss at most a when β<a. Order the others by decreasing coordinate with arbitrary tie breaking. For each let A_i be its hit event, p_i=β/x_i and

    α_i = 1−P(A_i | no earlier hit)/p_i.

Avoidance of earlier hits is decreasing and A_i is increasing in independent arc states, so 0≤α_i≤1 by Harris association. Remove duplicate checks at identical points or treat them as zero-length branches. With H(u) the negative log probability of no hit at coordinate at least u, the increment due to i on (0,x_i] is

    −ln(1−p_i(1−α_i)) = p_i(1−α_i)+O(p_i²).

Thus ∫H=βΣ(1−α_i)+o_T(1). The integrated remainder is O((β/a)βB/τ)→0 for fixed τ. Since βB≤4z/κ_τ, the same estimates apply uniformly.

Let H₀(u)=(t−u)_+, ∫H₀=z, and w(u)=min(exp(−u),λ). The tangent to exp(−u)(1−exp(−H)) at H₀ has slope w. Its integrated intercept is V₂(z)−λz. The utility for the retained checks is the integral of this concave function of H. Let Hgap denote the nonnegative integrated difference between its tangent and actual value.

There are m checks in [a,M] and h larger ones. For the latter, ∫₀^{x_i}w≤λ(t+1) so they have weight fraction at most θ=(t+1)/M<1. For the former bound w by λ. Hence success is at most

    V₂(z) + a − Hgap + λ[βm−z−βΣ_mid α_i+θβh]+o_T(1).

We need only plans attaining V₂(z)−o(1/τ) or better. The price bound β(m+h)≤z/(τκ_τ) gives

    |βm−z| + βh + βΣ_mid α_i + Hgap = O(ln τ/τ).

On [0,M], Hgap controls the integral of min(|H−H₀|²,|H−H₀|) up to a constant depending on z, by strict curvature on bounded sets and the positive limiting slope of the tangent gap at infinity. Therefore ∫₀^M |H−H₀|=O(√(ln τ/τ)). The same bound holds with H replaced by

    H_c(u)=Σ_mid (β/x_i) 1{u≤x_i},

since removing high checks and restoring lost intensity changes the integral in absolute value by O(ln τ/τ)+o_T(1).

For bounded differentiable f, or continuous piecewise smooth f, integration against these tails gives

    βΣ_mid f(x_i) = ∫₀^M (u f(u))′ H_c(u) du.

For H₀ the right side is ∫₀^t u f(u)du. This implies empirical coordinates converge to the law with density x/z on (0,t). Taking f=ln(t/max(a,u)), with derivative of u f bounded by O(ln τ), also proves convergence of the mean log mark to 1/2. The mean negative part of ln(t/x_i) is O(√(ln τ/τ)) by the same identity with f=(ln(u/t))_+. Consequently clipped marks max(0,ln(t/x_i)) converge in first Wasserstein distance to the exponential law of rate two. This uses weak convergence and convergence of the first absolute moments.

## Collision lower bound from small pieces

Let G be total generation length in wave one. We prove

    G + τΣ_mid α_i ≥ m [ln τ + 1 + J − 1/2 − o(1)].                 (1)

Drop middle leaves with α_i>η=τ^−1/2. Their fraction is O(ln τ/√τ)=o(1/ln τ). View retained checks as leaves, adding zero arcs for internal checks, and resolve forks into binary joins including zero depths. Prune unused arcs and suppress unary vertices. Let m′ be the retained number.

The negative log failure on sets of checks is submodular by F108. Thus the increment from adding i relative to any subset of earlier hits is at least the full increment, which implies the conditional hit probability relative to this subset is at least p_i(1−α_i). For an earlier retained j,

    P(A_j | A_i) ≤ α_i+p_j ≤ η+β/a.

Partition the retained tree into pieces of n through 2n leaves by the bottom-up cutting of F115 with n=ceil(ln²τ), leaving at most one smaller piece. For any i consider earlier retained leaves in its piece. The probability that some such leaf hits conditional on A_i is at most α_i+2nβ/a by the same subset argument. It is at least

    (1−O(n(η+β/a))) Σ_{earlier j in piece} P(A_j | A_i).

Indeed use the two-term inclusion bound. Given i hits, if j,k share the deepest common fork of the triple, add the deeper of j,k last. Its conditional hit probability given i and the other is at most η+β/a since the other certifies the same shared path. If i,j share that fork, add k last using the bound relative to i. The third case is identical with j,k exchanged. Each pair intersection is therefore bounded by η+β/a times one of the conditional marginals, counted at most 2n times. Zero arcs and ties respect the same argument.

At a retained fork f at depth s_f define y_f=β exp(s_f) and

    K_f=Σ_{i,j across the two children} 1/max(x_i,x_j).

Summing conditional marginals in each piece gives Σ y_f K_f there, since for earlier j the conditional probability is y_f/x_j. For all retained forks including connectors the generation length of the pruned tree is

    Σ_retained ln x_i − Σ_f ln y_f + ln(1/β).

There are O(m′/n) omitted connectors with −ln y_f≥−ln M. For every internal piece fork use

    −ln y_f + (1−o(1)) τ y_f K_f ≥ ln τ+1+ln K_f−o(1).

The aggregate additive error from conditioning is negligible as T→∞ at fixed τ. The discarded count times ln τ is o(m). The retained leaf log sum divided by m tends to ln t−1/2, since |ln x|=O(ln τ) on the middle interval.

Within each piece, ln K_f plus ln t is the F115 cost with marks ln(t/x_i). Clipping negative marks to zero changes the sum by at most 2n times the sum of their negative parts, which is o(m). Assemble the pieces by balanced pairing as in F115. All clipped marks are O(ln τ), so the additional cost per leaf is O((ln τ+ln n)/n)=o(1). The retained empirical marks still converge in first Wasserstein distance. Applying F115 to this assembly bounds the original sum of ln K_f over pieces below by m(J−ln t−o(1)), proving (1).

Sol collision_converse gave an alternative by following sibling branches conditional on a retained hit. Their earlier-hit probabilities at deep forks have small sum by the ratio of conditional to unconditional avoidance. The piece argument avoids estimating a global maximum tree size.

To finish the converse use C≥G+τ(m+h) in the tangent bound. Discarding the nonpositive high-check term −(1−θ)βh, the excess over V₂(z) is bounded by

    a + λ[z/(τκ_τ)−z−(β/τ)(G+τΣ_mid α_i)] + o_T(1).

Use (1), the bound on |βm−z| and the expansion of κ_τ. This proves the required upper coefficient.

## Attainment

Take C=B/2 and β as before. Now set a=t/√τ for the construction only. Let n=ceil(ln²τ). For phase v uniform on [0,1] choose n target coordinates

    x_i(v)=√(a²+(t²−a²)(i+v)/n),      i=0,...,n−1.

For each phase minimize Σ ln K_f on the n leaves. These costs per leaf converge to J−ln t uniformly in phase. Indeed, the marks ln(t/x_i) are a quantile grid for the truncated exponential law. Their empirical distribution converges in first Wasserstein distance uniformly since the error from quantile discretization is at most the range O(ln τ) divided by n. Apply F115 to any sequence of phases. The same argument gives average ln x_i=ln t−1/2+o(1).

Use actual fork coordinates y_f=1/(τ K_f). These increase strictly toward leaves by rotation optimality in F115. All are ≤t/τ<a and ≥a/(τn²). A group starts from coordinate y₀=t/(τ²n²) below all of them. A transition from coordinate y to y′>y uses length ln(y′/y). Generation work per leaf within the group is

    [Σ ln x_i + Σ_f ln(τ K_f) − ln y₀]/n
      = ln τ + J − 1/2 + o(1).

The choice n≫ln τ absorbs both endpoint terms. As in F113 hang the groups from binary prefixes ending at y₀, with fork spacing ln 4 and a short initial remainder. This adds O(1/n) work per check. Each whole prefix tree uses O_τ(β^−1/2) work and has vanishing hit probability as T grows.

Use a mixture of separate independent prefix trees with leaf counts in proportion to the phase law. This is a deterministic allocation approximating a continuous mixture. Select minimizing topologies by a fixed tie order among finitely many for each τ, and approximate by finite phase lists before taking T large. For example, approximate the integrals of work and the intensity functions in L¹ and L² by finite averages of the bounded measurable functions at fixed τ. The latter approximation follows also by integrating the mean squared error of independent sample averages. Integer rounding of counts of prefix trees loses vanishing normalized work. Sol price_build emphasized forming this mixture before applying the nonlinear success transform.

Consequently total leaf count m can satisfy

    βm = (z/κ_τ)/(τ+ln τ+J−1/2+o(1))
       = z[1+(ln 4+3/2−J)/τ+o(1/τ)].

To control the achievable exponent tail, start with additive single-path intensities β/x_i. For each check subtract the conditional union bound over earlier checks in its own prefix tree as a fraction of this intensity. This yields a lower bound on the actual exponent increments, by partitioning hits by their earliest successful leaf and using negative log failure ≥ hit probability, or directly using conditional probabilities given no earlier hit. Different prefix trees have additive exponents. Within a group, summing these fractions gives exactly Σ y_f K_f=(n−1)/τ. No leaf loses more than n/τ this way since each pair contributes at most 1/τ. In another group whose path diverges r steps above y₀ a hit per leaf has conditional probability at most 4^−r y₀/a. There are 2^(r−1) groups at this divergence, so additional loss per leaf is O(n y₀/a)=o(1/τ).

Write H₋ for the resulting nonnegative lower tail of exponents. In the phase mixture the uncorrected intensity measure is uniform on [a,t] with density 2βm/(t²−a²)=1+O(1/τ). The integrated loss is at most βm(1/τ+o(1/τ)), and its supremum is o(1) by the per-leaf estimate. Thus

    ∫H₋ ≥ z[1+(ln 4+1/2−J)/τ+o(1/τ)],
    ∫(H₋−H₀)² = o(1/τ).

For the second assertion, the missing bottom interval contributes O(a³), the density correction O(1/τ²), and squared loss at most the product of its supremum and integral. Both curves vanish above t. On [0,t] the derivative of exp(−u)(1−exp(−H)) at H₀ is λ and the second derivative has magnitude ≤1. Taylor's inequality now gives the matching utility gain. For each finite phase menu and fixed τ, all targets used are T/2+O_τ(1) from ground. F108 attains the continuation values to vanishing error. The construction uses leaf checks only.

## Evidence and limitations

Python 3.13.12, python3.13 -B verify.py. Independent recursion for the F115 interleaving witness at t=1, two phases, 8 through 512 leaves, prices 10³ through 10⁶. These tests use a feasible topology and do not optimize J. They check ordering, length accounting and the conditional union estimate against direct threshold probabilities. For 512 leaves at price 10⁶, scaled internal loss per leaf was 0.9980461 versus bound 511/512. Fixed small groups showed increasing excess generation with price, consistent with the need to amortize the prefix. Charged 118704 under 180000. Costs of inference unknown. Manifest 98b51ad51adaf59f38e3f8b3b7bebc003cfbbe7047237dbab06a0e6b6b9c3525. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Pass](https://archive.numdam.org/item/M2AN_2015__49_6_1771_0/) surveys multi-marginal transport, where one optimizes a joint law at fixed marginal distributions. The coupling here has a growing number of leaves and an optimized tree functional. The marginal itself follows from tangent stability in the two-wave problem. The result concerns successive limits, exact binary survival and paid perfect checks. It makes no claim about empirical software rates or uniformity in a growing number of waves. For more waves, does the price of coupling aggregate linearly, or do different continuation curves impose different depth laws?
