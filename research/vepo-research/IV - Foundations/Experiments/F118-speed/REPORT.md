# Speed and rare success with a growing number of verification waves

Consider m waves. Each starts from the deepest verified state, including ground. Choose any finite forest with independent new arc survival exp(−length), cost total arc length plus τ>0 for each named check. Learn all check results at the end of a wave. Only certified successes can seed later work. Let D be the largest successful advance in a wave, zero if none. Conditional on the plan, its law is independent of the past. Checkpoints above a remaining target can be truncated for success testing. The total hard budget is mc, c>0. Seek progress at least mv.

An action a is a deterministic one-wave forest, including idle. Write C_a for cost, g_a(s)=ln E exp(sD_a). For s≥0 put

    F_c(s)=sup Σ p_a g_a(s),      R(c)=sup Σ p_a E D_a,

where both suprema range over finite probability mixtures with mean cost ≤c. These are the upper concave envelopes in cost. The log moments mix linearly because the actions may occupy prescribed fractions of waves.

**Theorem.** At v<R(c) success tends to one. For 0<v<c the optimal success probability P_m satisfies

    lim −ln(P_m)/m = I_c(v) = sup_{s≥0} [s v−F_c(s)].

The limit is strictly positive iff v>R(c). At v≥c success is impossible because every positive certified advance requires a paid check. At equality v=R(c) only the zero exponent is asserted. For every accuracy in the exponent a fixed finite schedule of action frequencies suffices, without adapting those frequencies to outcomes. The verified starting point still advances with observations. For speed below the boundary at most two action types suffice.

## Converse

Conditional on the history, exp(sD−g_a(s)) has expectation one. Products over waves form a mean-one martingale, including under randomized action choices made before the fresh randomness. On every path the empirical action frequencies satisfy the budget, so the sum of log moments is at most m F_c(s). Markov's inequality gives the upper bound on success even for adaptive allocation. To apply this argument one can continue with idle actions after early completion.

We have g_a(s)≤s C_a. More usefully, since at most C_a/τ individual checks can be made, the union bound yields

    g_a(s) ≤ (s−1)_+ C_a + ln(1+C_a/τ).

Indeed bound the exponential of the maximum by one plus the sum of the exponentials on the hit events. These bounds permit arbitrarily long, rare advances. For 0<s≤1 convexity gives g_a(s)/s≤ln(1+C_a/τ). Therefore F_c′(0+)=R(c). Costs above N contribute at most c ln(1+N/τ)/N to the normalized slope, and at bounded cost the convergence to the mean is uniform by bounded support. This proves the criterion by convexity. Also 0<R(c)<c. Positivity follows by mixing one path with idle. Strict inequality follows by truncating the cost tail in the mean and using D≤C_a−τ for each nonidle action of cost ≤N (the ratio on the tail is bounded by ln(1+N/τ)/N).

## Attainment and compact reductions

Below speed, choose a finite mixture above the target and use integer counts rounded down with idle padding. The law of large numbers applies, or bound variance by a constant per wave. At fixed finite menu, mean maximization is linear with one cost constraint, giving the two-action statement.

For the exponent choose a single path of length L and a proportion q of active waves with q(L+τ)<c and qL>v, possible since v<c. Give it the rest of the waves idle. Its mean log moment is at least q(s−1)L. Hence with this action included all envelope maximizations of sv−F_c(s) can be restricted to a common compact s interval. On this interval any desired accuracy is attained by a finite menu. Indeed all feasible mean log moment curves are c-Lipschitz since D≤C_a. Use near-maximizing mixtures on a finite grid and collect their supports.

For that finite menu interchange minimum over the compact feasible simplex of frequencies with supremum over s≥0 in

    s v−Σ p_a g_a(s).

The expression is continuous affine in frequencies and concave in s. Equivalently apply compact minimax on increasing bounded intervals and use a converging subsequence of minimizing allocations. The resulting optimal fixed allocation has finite rate, so its average maximum possible progress is at least v. Mix in an arbitrarily small fraction of the strict-slack allocation above. The resulting allocation has strict budget slack and maximum progress above v. Convexity of the supremum in the allocation bounds its rate by the mixed rates.

Round these finitely many frequencies down, pad by idle, and use independent waves. For a target above the mean, choose an exponential tilt with limiting mean strictly between v and the maximum and arbitrarily close to v. Such a tilt exists by differentiating the finite mean log moment function. Under it the sample average concentrates by the variance bound. Restricting to a small interval about that mean contained above v, the density change back gives a success exponent at most the Legendre transform there, up to arbitrarily small error. Let the tilted mean descend to v. This transform is continuous in the interior of the attainable interval. For equality with the original mean use arbitrarily small positive tilts if nondegenerate. Below the original mean the direct law of large numbers suffices. Taking the mixture perturbation and menu error to zero proves the theorem. Sol speed_challenge independently obtained this construction, including the strict-slack precaution.

For effective approximation of F_c include a formal option to spend part of the cost at slope (s−1)_+ without using any wave mass. Its value is approachable by a vanishing fraction of single very long paths (or leaving the resource unused for s≤1). To fit the total mass, scale ordinary frequencies down by the vanishing fraction if necessary. Replacing all actions of cost >N by this option incurs error ≤c ln(1+N/τ)/N. At bounded cost, prune unneeded branches and suppress unary non-checkpoints. At most floor(N/τ) checks leave at most twice that many arcs after binary resolution. Round lengths down to mesh h, keeping zero arcs as needed. Under a monotone coupling the achieved maximum decreases by at most twice the check count times h, and cost cannot increase. The moment error on a bounded s interval follows immediately. This gives finite approximations for computable input parameters (cost boundaries can also be handled by mixing with idle). No small complexity bound is claimed.

## Adaptive and fixed plans can still differ

Use ticks of ln 2 for distance and cost, one tick per check. The test menu includes idle, a single path of one, two or three ticks, two checks on a two-tick chain, two siblings sharing one first tick and two independent single ticks. Each action's progress distribution has denominator eight. At c=3 ticks per wave and v=1 tick required per wave, speed for this menu is 5/8. The finite-menu exponent estimate is 0.1404315. At two waves the best fixed schedule gives success 28/64 while a fully adaptive allocation gives 32/64. At four waves the analogous counts are 1072 and 1376 of 4096. The adaptive negative log success per wave is about 0.20377 at twelve waves, above the asymptotic prediction.

Python 3.13.12, python3.13 -B verify.py retained a missing counter default error before adaptive evaluation. Replay python3.13 -B corrected.py. Exact integer dynamic programming computes finite probabilities, enumerating static action multisets through four waves. The limiting rate is a rounded one-variable search over finite-menu envelopes. The test menu is illustrative and its speed is not the continuous model's speed. Counts 3360+17727 under 180000. Inference costs unknown. Manifest e0813fdbc451d2d50a7fa357633a4a9de7d94327b817f089f6bef7bf7e3030ef. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Large deviation and risk-sensitive control for Markov decision processes](https://www.sciencedirect.com/science/article/pii/S0167691123000373) studies the connection between upside probability and exponential reward. The proof here specializes that duality to independently renewable forests with unbounded choices and a pathwise aggregate constraint. The cost tail reduction exhibits the limiting contribution of very long paths. No absolute priority claim. What is the exact maximum speed per cost if idle waves are allowed in abundance?
