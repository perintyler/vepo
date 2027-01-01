# When is one more terminal check worth paying for?

Preplan a finite rooted tree of extensions. Each arc costs its length and independently survives with probability exp(−length). All leaves are at depth T. A check succeeds if its entire path survives. No intermediate feedback. Let W* be the largest −ln P(no successful path) for at most n terminal checks and total generation work ≤nq. Every generated leaf under consideration is checked. Unchecked work can be discarded. Independent starts are available at the root.

Write p=exp(−T) and assume np tends to a positive finite v. Use

    L(b)=Σ_{j≥1} 2^(−j) ln(2^j b−1),       P(b)=Π_{j≥1}(1−1/(2^j b)).

Let b₀≈1.660561 be the larger solution of b=L(b), κ=P(b₀)/b₀≈0.306335.

**Two limiting laws.**

1. For fixed q>0, W*/(np) tends to κq for q≤b₀ and to P(b) with L(b)=q for q≥b₀. In the first regime a fraction q/b₀ of the checks suffices. In the second regime unused checks must be a vanishing fraction for limiting optimality.
2. For q→∞ with T−q→∞, the relative deficit from n independent full paths is asymptotic to 4 exp(−q). More precisely,

        [n(−ln(1−p))−W*]/(np) ∼ 4 exp(−q).

This uniform statement includes q near T with diverging savings T−q. It cannot hold up to q=T where independent paths give zero deficit. Work is in cumulative hazard units with linear cost. Exponent measures reliability, not a rate of completed software tasks.

## Supporting prices for the two budgets

Use F107 with a price τ≥0 per leaf, optimizing W/(C+τm) where C is total arc length and m actual leaves. Here are the exact changes to that proof. For τ>0 use depth-first blocks as there, adding τ to each leaf charge. Duplicated prefix cost is still ≤CT/exp(T/2). Each block now has ≤(exp(T/2)+T+τ)/τ leaves, giving W=o(1) without cutting. Redundant tips can be deleted and a best component retained. Stationarity is unchanged since every fork perturbation preserves m. In the identity for AW−C with A=(C+τm)/W subtract τm, which adds τ/b to the function φ of terminal mass.

Consequently the limsup of exp(T) times that optimal rate is bounded by exp(1−min φ_τ), with

    φ_τ(b)=ln b+(L(b)+τ)/b−ln P(b),    bφ_τ′(b)=1−(L(b)+τ)/b.

Because φ₀ minimizes at b₀, adding τ/b cannot move a minimizer left. On [b₀,∞), b−L(b) is strictly increasing from zero by strict concavity of L and the two roots. Thus the minimizer satisfies b=L(b)+τ, and the rate bound is P(b)/b. Taking τ=0 for q≤b₀ and τ=b−q otherwise gives the upper bounds. A positive supporting price forces asymptotic saturation of the check constraint.

To attain, use F107 binary trees with k=2^J leaves, J=floor(T/(3 ln 2)), terminal mass b (use b₀ below threshold). Set A by

    A+kb−1=exp(T)b / Π_{j=1}^{J−1}(1−1/(2^j b)).

This adjusts the positive top stem for exact height since A is of order exp(T) and k²=o(exp(T)). Work per leaf tends to L(b), by the telescoping cost ln(A+kb−1)+Σ_{i=1}^{J−1} k 2^(−i) ln(2^i b−1). Also W/(kp)→P(b) by W=ln(1+(kb−1)/A). Repeat independently as many complete groups as both budgets allow. Since k=o(n), the used fraction tends to min(1,q/L(b)). This proves the first law and sharpness of the supporting prices. Expanding L=ln(4b)+O(1/b) and P=1−1/b+O(1/b²) predicts the second law in successive limits only.

## Counting collisions at arbitrary heights

Sol checks_frontier gave a simpler converse. W on subsets of leaves is submodular since forks sum exponents and arcs act by increasing concave functions. In random insertion order a nearest neighbor precedes each leaf with probability 1/2 when available. Its two-leaf loss is at least p(exp(−d)−p) where d is the pendant length, by comparing log failure for the pair with independent paths. Isolated leaves have d=T. Jensen gives a leading coefficient of at least 1/2 using only the pendant arcs.

For the sharp coefficient, resolve all forks, including the root, into binary merges with zero extra lengths. A merge at remaining height h combines effective sizes x,y to z, where size means survival probability multiplied by exp(h) and includes the outgoing arcs. Size is constant along an arc. At leaves it is one. Thus

    z=x+y−xy exp(−h),    1≤max(x,y)≤z≤exp(h).

For r(x)=−ln(1−px)/p, r(x)+r(y)=r(x+y−pxy). Since r′≥1, the loss D=m r(1)−W/p satisfies

    D=Σ [r(x)+r(y)−r(z)] ≥ Σ xy(exp(−h)−p).

The top may include a stem, which preserves size. Clip x,y at 4M for fixed M≥2 to get a,b. Put S=Σ ab exp(−h). Then D≥S−16mM²p. To control S introduce ψ(x)=2 ln((M+1)x/(M+x)). Each merge satisfies

    ln(ab) ≥ ln 4 + ψ(x)+ψ(y)−ψ(z) − 2 ln(1+1/M)−2ab exp(−h).

Indeed when x≥4M, ψ(z)≥ψ(x) and exp ψ(y)≤Mb using (M+y)²≥4My for y≤4M and (M+1)²≤4M² otherwise. Likewise with x,y reversed. For two unclipped children put u=x+y. From (M+x)(M+y)≥M(M+u),

    exp(ψ(x)+ψ(y)−ψ(u)) ≤ (1+1/M)²(xy/u)² ≤ (1+1/M)²xy/4.

And ψ(u)−ψ(z)≤2 ln(u/z)≤2xy exp(−h) since z≥1.

For m≥2 sum and apply Jensen. The m−1 merge heights sum to C−T by counting all arc lengths. With q′=C/m and root size Z,

    S/[(m−1)exp(−q′)] ≥ 4/(1+1/M)² exp((T−q′−ψ(Z)−2S)/(m−1)).

A competitive sequence has (n−m)r(1)+D=O(n exp(−q)), otherwise pass to any subsequence with bounded scaled loss for the liminf. Then m/n=1−O(exp(−q)), q′≤q+o(1) and S/m→0. Also ψ(Z) is bounded for fixed M. Divide by n exp(−q), use p exp(q)→0 and send M to infinity last. This proves the uniform lower bound on deficit.

## Matching construction

Put s=T−q, J=floor(s/(2 ln 4)), k=2^J, w=q−2s/k. Use groups of k with a balanced binary topology and merge heights from the bottom

    h_i=w+(i−2)ln 4,   i=1,...,J.

All lie in (0,T) eventually. Average work T/k+Σ 2^(−i)h_i equals w+(T−w−J ln 4)/k, at most q−s/k eventually. Spend T on each of fewer than k remaining leaves. Since k²≤n eventually this fits. At each merge x,y≤2^(i−1), so xy exp(−h_i)≤4 exp(−w). Summing size losses and using r(Z)≥Z per group gives normalized deficit per leaf at most 4 exp(−w)+O(p), as required.

## Evidence and scope

Python 3.13.12, python3.13 -B bounds.py, seed 108. Tested supporting prices at 8 masses against 40 trial masses, the clipped inequality and telescope on balanced, random, comb, fully correlated and fully independent trees through 128 tips, and high-budget constructions. The scaled size deficit at q=4, s=12 is 14.09 for this conservative construction, at q=1000, s=60 it is 4.00023. The printed error covers the log correction and leftover singletons analytically for n≥k², before floating point roundoff. These are construction tests only. Sol clipped_mass independently audited the two clipping cases and order of limits. Charged 67684 under 180000. Inference costs unknown. Manifest de7e84401d9dcb962de46743b1a3122abf374800ca968c3e5c3b3b63c071525f. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Singhi et al.](https://arxiv.org/pdf/2504.01005) compare generating more candidates with spending compute on generative verification. Here a perfect terminal decision costs one check. The optimization concerns correlated generation via shared ancestry. No verifier error, adaptive retries, timing or actual workload behavior inferred. No novelty assertion. What replaces coefficient four for bounded savings T−q?
