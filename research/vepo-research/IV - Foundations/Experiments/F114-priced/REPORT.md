# Unequal terminal branches can pay at every checking price

Every new arc independently survives with probability exp(−length). Each wave pays total arc length plus τ>0 per named check. The plan may branch arbitrarily but cannot see results until the wave ends. Start wave two from the deepest verified success of wave one, or ground on failure. No unresolved work carries forward. Success requires certified progress T, subject to total budget B on every outcome. Let κ_τ=P(b)/b with b=L(b)+τ chosen above the F107 optimizer at τ=0, using L,P from F108. Take T→∞ with z=(κ_τ B/2)² exp(−T) fixed positive, t=√(2z).

**Theorem.** If every independent first-wave component has a single target depth, optimal success tends to V₂(z)=1−(1+t)exp(−t). Allowing different targets to share a prefix increases success strictly at every finite τ, even if only leaves may be checked. As τ→∞ after the large-T limit, the gap is Θ_z(1/τ). The lower and upper statements apply to liminf and limsup respectively, without needing a separate limit-existence theorem for mixed priced plans.

This contrasts with the single final target in F110, for which perfectly balanced components maximize the freely repeatable rate. Here each verified depth has a different continuation value.

## Equal-depth components

The proof of F112 applies with κ replaced by κ_τ. F108 gives both the upper bound for long targets and attainment with many groups for work of order exp(depth), including terminal fees. For first-wave spend C define β=κ_τ(B−C)exp(−T). A point at depth d corresponds to coordinate u=β exp(d), with asymptotic second-wave success V(u)=1−exp(−u) at fixed u>0 when remaining depth diverges. Attaining failure exponent h at coordinate u in wave one costs h u in normalized work (actual work multiplied by κ_τ β). The total available is at most z with equality at C=B/2. The F112 optimal exponent menu has density one on (0,t), giving cumulative tail H₀(u)=(t−u)_+. Finite positive menus approximate it.

## Substitute a pair of unequal tips

Use the same optimal binary groups at nominal u with b as above. Let q=1/b. Change each terminal pair from lengths ln b, ln b to ln b−d, ln b+d where 0<d<ln b. Both work and check count are unchanged. Conditional on a sound parent, success of at least one child now has probability 2q cosh d−q² and the deeper child succeeds with probability q exp(−d). The previous probability was 2q−q².

Earlier layers apply f_i(v)=r_i v(2−r_i v), where r_i=1/(4−4q/2^i), i=1,2,... . Divide each composed output by the product of its linear factors 2r_i and write F_q(v) for the limiting normalized output. This limit is positive for v>0 up to one since the product of corrections converges by geometric decay. It is increasing, with F_q(v)/v decreasing. It is also 1-Lipschitz by the finite compositions. Set

    R₀=F_q(2q cosh d−q²)/F_q(2q−q²),     R₁=F_q(q exp(−d))/F_q(2q−q²).

As in F113 the common stem cancels and per-group hit probabilities vanish, so ratios transfer to failure exponents. One nominal unit of intensity gives R₁ at u exp(d) and R₀−R₁ at u exp(−d) in the cumulative tail. These masses priced separately cost u G, where

    G=exp(−d)R₀+(exp(d)−exp(−d))R₁.

At zero G=1. The right derivative is 2R₁(0)−1≥q/(2−q)>0 since R₀=1+O(d²). Choose d small enough for G>1 and d≤ln 2.

Take an interval I=[t/4,t/3]. Insert the modified groups with nominal density

    g = 1 / [2((R₀−R₁)exp(d)+R₁ exp(−d))]

on I. Remove exactly the corresponding pushed-forward intensity from the original separate menu. Both images are inside (0,t), and even where they overlap the removed density is at most one half by change of variables. Thus we retain H₀ exactly while saving S=g(G−1)∫_I u du>0 of normalized work. Scale the modified menu by z/(z−S)>1 to use the whole budget and strictly improve the success integral ∫ exp(−u)(1−exp(−H(u)))du. This uses equal work in the two waves. For attainment approximate each nonnegative density by finite menus at interval averages, preserving cost. At each fixed discretization use independent copies rounded down, then take finer menus. All perturbed targets are feasible for large T.

## High-price lower bound

Take d=ln 2 for large τ. Uniformly near q=0 and at input v=O(q),

    F_q(v)=v−(1/4+O(q))v²+O(v³).

Indeed in linear-normalized coordinates each update subtracts c_i times the square of the current value, where c_i=(r_i/2)Π_{j<i}(2r_j). These coefficients have bounded sum, equal to 1/4 at q=0 and varying by O(q), by geometric domination also of their derivatives. All normalized values differ from v by O(v²). The weighted linear inputs total 2q−exp(−d)q² and weighted squared inputs total (exp(d)+3exp(−d))q²+O(q³). Hence

    G = 1 + q [1−(exp(d)+7exp(−d))/8] + O(q²).

The bracket is 5/16. The density g has a positive finite limit, q∼1/τ and the success integral has positive derivative under scaling. This proves the claimed order from below. Sol menu_swap independently checked the expansion and derivative.

## Matching upper order

We allow arbitrary first-wave checks, including ancestors. Use V(β exp D) as the continuation payoff at deepest sound depth D. The replacement is valid as an upper bound up to o(1) at fixed τ uniformly over spending choices. For remaining length above any sufficiently large constant the rate bound of F108 inflates κ_τ by an arbitrarily small factor, a uniformly small absolute change in V. Reaching closer than that constant has vanishing probability by E exp D≤1+C. If β=0 only early completion can help.

Put λ=exp(−t), M=t+2, and choose

    w(u)=min(exp(−u), λ max(0,1−ln(M/u)/τ)).

For H(u)=−ln P(β exp D<u), integrate exp(−u)(1−exp(−H)) against du. Upper bound this integrand by wH plus the maximum intercept over H≥0 at fixed w (supremum for w=0). At w₀=min(exp(−u),λ) the integrated intercept equals V₂(z)−λz by F112. Changing w₀ to w increases the intercept by at most

    ∫₀^M λ [r(u) H₀(u) + r(u)] du ≤ λ (t+1) M/τ,
    r(u)=min(1,ln(M/u)/τ).

To see this, integrate the derivative of the intercept, −ln(exp(−u)/w), in w where active. The old optimizing exponent is H₀ and the additional integral of −ln v for v between 1−r and one is at most r. For u>t the original price w₀ is smaller than λ, so the same bound with H₀=0 follows by restricting to the active range. In fact the H₀ term can be retained explicitly when comparing numerical constants.

To bound ∫wH let x_i=β exp(d_i) for each checkpoint. Coordinates below M exp(−τ) need no consideration since w vanishes there, including the baseline β at large T. For all other coordinates p_i=exp(−d_i)=O_τ(β). Separate those with x_i>M for free in this upper bound. Their independent exponents contribute at most λβ(t+1)/M+O_τ(β²) each, using ∫w≤λ(t+1).

For the remaining checks sort by decreasing x, breaking ties consistently. Charge each path only its incremental length l_i outside the union of preceding paths in this list. Their sum is at most total arc work. For all thresholds up to x_i the exponent increment on adding i is the same, and it is zero above x_i. By submodularity of negative log failure the increment is at most the one relative to any single preceding path (fork sums and increasing concave arc transforms, with a checked ancestor capping the local exponent). Equivalently apply F108 after attaching vanishingly short twigs at internal checks.

As Sol price_loss observed, the earlier path j sharing the longest prefix survives conditional on i with probability exp(−l_i)x_i/x_j. This is at least exp(−l_i)x_i/M. The pair deficit in log exponent relative to independence is at least P(i and j)−p_i p_j by comparing the logs of the two failure probabilities. Thus the increment is at most

    p_i [1−exp(−l_i)x_i/M]+O_τ(β²).

For the first path use l_i=d_i, absorbing the correction in the error. There are at most B/τ checks, so summed errors vanish. Since ∫₀^{x_i}w≤λ x_i (1−R/τ), R=ln(M/x_i)∈[0,τ], each such path contributes to ∫wH per charged cost τ+l_i at most λβ times

    (1−R/τ)(1−exp(−v))/(τ+l_i) ≤ (1−exp(−v))/(τ+v),    v=R+l_i,

apart from the summable errors. This last quantity has maximum 1/(τ+r+1) with exp(r)=τ+r+1 at the positive solution. For large τ the separate large-coordinate checks also fit that rate using price τ alone. Therefore

    ∫wH ≤ λ β C/(τ+r+1)+o(1) ≤ λ z/[κ_τ(τ+r+1)]+o(1).

Finally r=ln τ+o(1) and 1/κ_τ=τ+ln τ+ln 4+1+o(1), by L(b)=ln(4b)+O(1/b), P(b)=1−1/b+O(1/b²). The integrated tangent bound proves an excess of at most

    λ[(t+1)M + z ln 4 + o(1)]/τ

in the successive limits. There is a wide gap between constants.

## Evidence

Python 3.13.12, python3.13 -B verify.py then python3.13 -B corrected.py. At z=1 tested eleven prices from 0.01 to 10^6. The final price gave τ(G−1)≈0.312495 at shift ln 2, compared with limit 0.3125. The resulting scaled improvement was about 0.000869. These are illustrations using truncated products and limiting menus. The first run omitted the old H₀ term from the last column and is retained as a failed estimate. The corrected expression gave a scaled upper estimate about 2.34 there. Use that column only in the high-price regime where the large-coordinate comparison holds. Charged 44198 twice under 180000. Inference costs unknown. Original manifest 52403b0bfb43a84891f8b110270b51ce1be032ba2d0d60ab63c18cfd72b5f073 and correction manifest 10c0d39fb619d0287149b3888658f9ff2e6627da5427abb60530f6a4b724d0af. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Benoit et al.](https://cdn.vanderbilt.edu/t2-my/my-prd/wp-content/uploads/sites/2355/2017/02/topc16-j.pdf#page=10) analyze verification cost and optimal checkpoint periods in the presence of failures. Our objective is a probability under a hard budget, with a fixed opportunity for parallel feedback, and no recovery after an invalid ancestor. The result depends on the idealized model. Is the leading high-price coefficient determined by coupling a continuum of desired depths into small trees?
