# Independent paper challenge

UTC 2026-12-19T21:28:13Z. Cost one paper review, inference unknown. An unsanctioned numerical exploration command ran during this review. Its output was not consulted, and the argument below uses only the paper model.

Normalize B=1, put β=1−α, λ=α/β, and write W for the class weight, S for its viable weight. The sharp additive excess above ratio one appears to be the following. Define d(W)=W/β−(W−1)_+ and
[
f_W(t)=(W-1)_+ +(1/\rho-W)(1-e^{-\rho Wt}).
]
Put (k_0=(1/\rho-1)/(1+\lambda/\rho)) and (t_c=-\log(k_0\lambda)), with (t_c=+\infty) when the product vanishes. If (\beta t_c\le k_0), the excess is (k_0). Otherwise it is the first intersection
[
\beta t_* = \sup_{W>1/\rho} f_W(t_*)/d(W).
]
The intersection has (0<t_*<t_c), and a finite active W exists. This concerns the infimum of a uniform guarantee over finite instances, with adversarial lower bounds approached along finite batches.

**Upper bound.** Assign independent clocks with rates (w_i), expire at (t), and skip classes already revealed. The class succeeds with probability (1-e^{-St}). A nonseed of weight w is tried with probability (w(1-e^{-(S+w)t})/(S+w)), so expected class cost above native is bounded by ((W/S-W)(1-e^{-St})). This is nonincreasing in S: (W(1/S-1)(1-e^{-St})) is a sum of decreasing terms, using ((1-e^{-St})/S=\int_0^t e^{-Sx}dx). Use S≥ρW and (u_i≥w_i/\beta). An unsupported row contributes at most (\beta t) times its native benchmark. For W≤1, (f_W(t)≤Wt). For (1<W<1/\rho), the identities
[
 f_W(t)=1/\rho-1-(1/\rho-W)e^{-\rho Wt},\qquad
 1/\rho-1-k_0d(W)=k_0\lambda(1/\rho-W)
]
show (f_W(t)≤k_0d(W)) whenever (t≤t_c). For (W>1/\rho), the same identities give the upper bound at (t_c) and a strict violation of (k_0) for some W just above (1/\rho) when (t<t_c). The latter also applies at every finite t when (t_c=\infty). The envelope decreases continuously for t>0 (the large-W limit is 0 for positive λ and (k_0) for λ=0, locally uniformly in t). It is bounded at sufficiently large t, so the intersection exists in the second regime. At that intersection its value is strictly above (k_0), excluding the large-W limit and giving a finite maximizer.

**Adaptive lower bound.** For each active W, use M hidden classes of m equal-weight rows, uniformly permuted among all labels, with (a=\lceil\rho m\rceil) uniformly chosen viable rows per class and unsupported weight (Mh), rounded in units of W/m. All native costs attain equality in (u=w/\beta). Assume (h>0). Grant the algorithm W, M, m, a and the unsupported count. A repeat of a refusal, or a probe of a known class, has no benefit. Allow all native decisions to be deferred and charge the most favorable service cost after discovery. These relaxations only favor the algorithm.

Include in an analyst's filtration the latent source category of each failed probe, but never the identities of unprobed rows. Permutation symmetry among eligible labels survives this extra conditioning, irrespective of how the next label is chosen using visible history. If R eligible rows remain and C classes are still hidden, the conditional probability of success is exactly (aC/R): every viable row of an unrevealed class is still eligible. If Q probes have occurred, (R=m(C+H)+O(Q)), where H is the initial unsupported count divided by m. In particular earlier refusals inside hidden classes reduce R and may improve success probability. Simply treating each probe as sampling with replacement would drop precisely this effect.

For Q≤LM with fixed L, (H/M\to h/W>0) keeps R bounded below by a positive multiple of mM, and the aggregate error in replacing R by (m(C+H)), in the drift of C/M per unit Q/M, is (O_L(1/m)). The normalized success-count martingale has quadratic variation at most (L/M) in expectation. The drift is uniformly Lipschitz on the state interval, so the Euler error estimate and the maximal martingale inequality give uniform convergence in probability on this horizon, by extending probing to the horizon in the analysis even after an algorithm stops. As (m,M\to\infty), the deterministic trajectory parametrized by exposure t is
[
 C/M=e^{-\rho Wt},\qquad Q/M=ht+(1-e^{-\rho Wt})/\rho.
]
Indeed (dc/dq=-\rho c/(c+h/W)) for (c=C/M,q=Q/M). This derivation is valid at arbitrary adaptive stopping on the bounded horizon. The excess over the informed benchmark per class is consequently (f_W(t)+ht+o(1)), uniformly in the stopping rule in expectation. The benchmark per class converges to (d(W)+h/\beta) when W≥1.

For a putative uniformly bounded ratio, (E[Q]/M) is bounded by a constant independent of m and M for each fixed W,h, since every probe costs one. Truncating at LM can raise costs by at most MW on the tail, as further savings per row are bounded by its w. Markov's inequality makes this loss per class (O(1/L)). Send m,M to infinity first, then L to infinity. The resulting lower bound is the infimum over t≥0 of the displayed deterministic excess divided by the benchmark, even for randomized adaptive policies. Averaging is over a fixed prechosen distribution, so a uniform fixed-instance guarantee must obey this bound.

At the intersection take a maximizing W and (h=-f'_W(t_*)>0). The function (f_W(t)+ht) is convex for this W and minimized at (t_*); both summands individually attain excess ratio \(\beta t_*\) against their respective denominators there. In the fixed-size regime take W=1/ρ, where (f_W(t)=1/\rho-1) for every t, and send positive h to zero after taking the other limits. This proves a one-size lower bound with arbitrarily small unsupported ballast in that regime, and a one-size lower bound with positive unsupported weight in the intersection regime.

**Limits.** The lower proof requires many tiny equal-weight rows and viable rows in each planted class, with a randomly hidden partition and asymptotic density. It does not establish a finite extremizer, a no-unsupported lower bound in the intersection regime, or a restriction of the hard instance to a single viable row. Earlier refusals can materially affect a finite residual class, and their uniform error is justified only on the truncated horizon with positive ballast before the ordered limits. Experimental observer assumptions are outside this claim.
