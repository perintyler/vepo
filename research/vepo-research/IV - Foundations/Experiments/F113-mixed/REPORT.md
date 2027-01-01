# When different checkpoint depths share generation

Keep F112 with two waves, required hazard T→∞ and z=(κB/2)² exp(−T) tending to a finite positive number. κ≈0.306334912665 is the F107 constant. Relax the first wave to any finite preplanned forest of independent arcs, survival exp(−length), cost total length C. Check any finite set of points for free. All results arrive simultaneously. From the deepest sound point at depth D (zero by default), spend at most B−C on the remaining T−D using new independent arcs. No reuse of unresolved work. Checkpoints can equivalently be required to be leaves in a supremum, using an arbitrarily short side twig and paying for it by a vanishing work reserve. No results influence a plan within a wave.

**Theorem.** The optimal success probability has a computable limit strictly above the F112 bound for every z>0. Equal work per wave suffices. The cost of generation alone does not determine the value of a portfolio. The structure of the verifiable intermediate states matters.

## A strict counterexample

In the F112 optimum let t=√(2z), β=κ(B/2)exp(−T) and label advances d by u=β exp(d). Success from there in the second wave tends to V(u)=1−exp(−u) for fixed positive u, by F108. The first-wave optimal tail exponent for separate equal-depth components is H(u)=(t−u)_+. It is approached by finite menus of equal intensity using balanced F107 groups with terminal mass b≈1.6605614.

Also check every parent of the terminal arcs in those groups. A group aimed at u gives an additional fallback at u/b. The probability of reaching some terminal parent divided by the probability of reaching a terminal has a limit 1+ρ strictly greater than one. To see this, start x=1,y=1−(1−1/b)². For each earlier binary layer apply to both

    f_i(v)=r_i v(2−r_i v),       r_i=1/(4−4/(2^i b)),    i=1,2,...

The common initial stem cancels from the ratio. Each update multiplies x/y−1 by (2−r_i(x+y))/(2−r_i y), between 1−r_i x and one. Since x decays at least geometrically with ratio 2r₁<1, the infinite product is positive. Each group success tends to zero, so this same ratio holds for negative log failure. Replication adds these exponents. Below the fallback depth the parent event contains terminal success, so only the excess exponent is added. The limiting tail becomes H(u)+ρH(bu).

For a given finite menu the best continuation depends only on the deepest verified success. Pass to finer menus after T tends to infinity as in F112. Integrating the tail against V′ gives an improvement over the optimal separate-component success of

    exp(−t) / b · [t−(1−exp(−ρt))/ρ] > 0.

At z=1 this predicts about 0.43009 instead of 0.41306. This is a lower bound for mixed trees. The extra checks are essential to this example.

## A finite approximation for the unrestricted limit

First solve an auxiliary problem. Let β→0 and give the forest normalized budget βC≤Z, with fixed Z>0. Optimize E V(β exp D). The following finite optimizations bracket the limit with vanishing gap.

Fix a grid x_j=δ exp(jh) for −a≤j≤L, where a,L are positive integers, δ,h>0, M=x_L and p=exp(−h). Cut at coordinate x_−a. Enumerate nonempty forests F of at most N paid vertices with free root, mesh h and depth at most a+L. For each forest let c_F be work and w_Fj the probability of reaching level a+j, j=0,...,L. Missing levels give zero. Write ΔV_j=V(x_j)−V(x_(j−1)) for j≥1 and ΔV₀=V(δ). Optimize over nonnegative work shares summing to one,

    Q(Z) = max Σ_{j=0}^L ΔV_j [1−exp(−Z Σ_F θ_F w_Fj/(x_−a c_F))].

This is a finite concave maximization on a simplex. The shorthand Q suppresses grid parameters. It is computable by rational nets and continuity with an explicit Lipschitz bound from the finite coefficients.

### Upper bound

Choose phase s∈[0,h) and depth d_j=ln(x_j/β)+s. Count all arcs crossing grid depths j>−a through L. Some phase avoiding vertices has h times the total count at most C by integration. Expose all crossings for free. Connecting each to its previous crossing by a separate independent step of length h, while independently duplicating shared prefixes, only increases probabilities of reaching each specific level. Indeed, for any split of an arc, condition on all other arc states. The union of paths requiring at least one of the copies succeeds with probability at least the former probability if any are able to use the arc. Do this one duplication at a time. A single path can still be subdivided freely.

Before replacing sharing, any reached point rounds down to a crossing, losing a factor less than exp(2h) in coordinate after removing the phase. Values below the first scored level cost at most exp(h)δ and above the last at most exp(−M). Since the derivative of V in log coordinates is ≤1, total utility loss is bounded by

    E_grid=2h+exp(h)δ+exp(−M).

Below the cut, group paid mesh vertices in preorder into blocks of N−a−L>0 vertices. Restore at most a+L missing ancestors per block, belonging to the first vertex's path. The first block needs no restoration. The total suffix work increases by a factor at most N/(N−a−L). Independent copies preserve the upper bound on threshold probabilities. If a block contains descendants of several cut points, treat their forests as separate types, each having at most N vertices. For each such forest take a separate independent prefix of length d_−a, at no charge in this comparison. This gives a hit at level j with probability exp(−d_−a) w_Fj, of negative log failure at most β w_Fj/(x_−a−β). Thus the limsup is at most

    Q(Z N/(N−a−L)) + E_grid.

### Lower bound

Set s=0. For each type separately, combine enough copies into a pack with N to 2N paid vertices, taking disjoint suffixes at a common root. Its chance w of reaching any fixed scored level is ≤2N p^a=:ε by a union bound over paths. It is at least (1−ε) times the number of copies times the corresponding w_Fj by the two-term inclusion bound. Take ε<1.

Attach such packs to binary prefixes of length d_−a, with a short initial remainder and J=floor(d_−a/ln 4) fork levels of step ln 4. Work per pack added by the prefix is at most 2 ln 4. The survival probability for hitting a level in a whole group is at least

    exp(−d_−a) 2^J w (1−ε).

Indeed the binary update v↦(v/2)(1−v/8) at each level loses at most w/4 in summed relative corrections by geometric decay. Negative log failure dominates hit probability. Buy independent groups with the indicated work shares, rounding down. Group size in work is O(β^−1/2) for fixed grid and N, so lost normalized budget vanishes. The liminf is at least

    Q(Z (1−ε)²/(1+2 ln 4/(Nh))).

Sol transfer_check audited this argument, emphasizing binary branching and providing a pairwise alternative to the update bound. Given one pack hits, the conditional chance another hits across r levels of divergence is at most 4^(−r)w, with 2^(r−1) such packs.

### Convergence and second wave

For every Q above a multiplicative change of input by a factor q changes its value by at most |ln q|, using the log derivative bound for V and Σ ΔV≤1. With fixed δ,h,L let a increase and N be of order exp(ah/2). The two multiplicative errors tend to one. Then take δ,h small and M large. This proves existence, computability and continuity at positive Z of the limiting auxiliary value U(Z). The construction uses only finitely many levels at fixed approximation accuracy.

For the actual two-wave upper bound take K>κ and β=K(B−C)exp(−T). Second-wave success is at most V(β exp D) except possibly for remaining depths below a constant d₀(K), by F107. Reaching that close has probability at most (1+C) exp(d₀−T) since E exp D≤1+C. The latter inequality integrates the probability of reaching depth d against exp(d) dd, using a union bound over the width at d. This error vanishes uniformly. If C=B only early completion can help. Otherwise β→0 and βC≤KB² exp(−T)/4. Monotonicity, continuity and K decreasing to κ give an upper bound U(z/κ). The same limit holds if z merely converges to the stated value.

For attainment take C=B/2, β=κ(B−C)exp(−T). The finite-grid lower construction uses first-wave lengths T/2+O(1) at every scored level. From each such level buy the F108 independent groups, attaining V(x_j) asymptotically. At an unscored outcome one can give up. This proves equality. A fixed small reserve in both budgets can be taken before sending its fraction to zero, permitting a finite number of positive but arbitrarily short checking twigs for each finite tree.

## A simpler upper estimate

Sol mixed_upper obtained a simultaneous bound by counting crossing arcs. If H(u) is negative log failure to reach coordinate u, then at u=β exp(d) it is at most width(d) times −ln(1−exp(−d)) by splitting all shared prefixes. Compare [Harris association in Lyons and Peres, chapter 5](https://rdlyons.pages.iu.edu/prbtree/book_pb.pdf#page=179). On every compact positive interval this implies ∫H≤Z+o(1). The single-level bound also gives H(u)≤(κ+o(1))Z/u by F107. Maximizing ∫exp(−u)(1−exp(−H))du with those relaxed constraints gives H(u)=min(κZ/u,(λ−u)_+) by the pointwise multiplier exp(−λ). Choose λ to exhaust the integral budget. This bounds the limsup by truncating tails of the utility integral and letting the bounds converge. No simultaneous attainability claim. At z=1, writing x for the smaller crossing root gives λ=x+1/x and 1+x²−2 ln x=1/κ.

## Evidence

Python 3.13.12, python3.13 -B verify.py. At z=1 the last ratio computation gave ρ≈0.12312. A 24-target construction at T=96 yielded 0.413014 before parent checks and 0.430033 after. Direct finite-tree recursions compute the probabilities with rounded replication and small work tolerance. Midpoint quadrature gave about 0.70023 for the relaxed upper estimate. These are floating illustrations. The computability proof uses rapidly growing enumerations that were not attempted. Charged 58666 under 180000. Inference costs unknown. Manifest 6ca9ea102756661c5a1ae1bd05edbeeece0182d93b445dd6755f017df2728f2c. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Compared with F112 and [adaptive ProbeMax](https://arxiv.org/abs/2210.07556), a single generated tree can deliver several nested levels of verified progress. The error bounds concern this specific independent arc model. How does the value of freely choosing many checkpoints change under a strictly positive checking price?
