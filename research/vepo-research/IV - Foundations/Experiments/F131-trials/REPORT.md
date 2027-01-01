# When to stop checking a batch of independent investigations

One trial produces n≥2 binary hits, with all zeros denoting failure. Trials are iid from one unknown law. Test uniform against any law with fair marginals and all-zero probability at least ε. Both errors must be at most 1/4. Assume q=2^−n < ε ≤ 1/2 and put Δ=ε−q. Below this range the null itself is allowed at ε≤q. Above 1/2 the alternative is empty.

## Main theorem on paid reads

Suppose each bit read costs one, a new trial costs nothing, and the total budget is a hard bound.

* With arbitrary stopping inside a trial, the necessary and sufficient budget is Θ(ε/Δ²).
* If the number of reads for each new trial must be committed before seeing it, the budget is Θ(log₂(1/ε) ε/Δ²), even with adaptive choices between trials.

The constants are universal. In particular when ε is well above the independent failure rate, these costs are of orders 1/ε and log(1/ε)/ε. The difference concerns the ability to **save** unused reads. The theorem does not assume positive examples are available on demand.

### Upper bounds

In B=ceil(64ε/Δ²) trials count full all-zero outcomes. Reject at an empirical fraction at least q+Δ/2. By Chebyshev the null error is at most 4q/(BΔ²). The worst alternative miss is attained at the smallest allowed probability by binomial monotonicity, thus is at most 4ε/(BΔ²).

Read each trial only to the first one, or until all bits are exhausted. Under the null each trial costs less than two reads in expectation. At a total cap of 16B reject on exhaustion before completion. This can increase the null error by at most 1/8 by Markov and can only decrease the miss probability. No assumption about fast stopping under the alternative is needed.

For precommitted sizes use t=min(n,ceil(log₂(2/ε))) bits per trial. Their all-zero probability is at least ε under any alternative. The null probability is q for t=n, otherwise at most ε/2. Use the same binomial test with this new baseline and gap at least Δ/2, increasing B by a constant factor if needed.

### Lower bounds

Mix the uniform law with the fair common bit copied n times, giving the latter weight λ=Δ/(1/2−q)≤4Δ. This is a valid alternative. On t distinct reads the same mixture holds, even for adaptively chosen fresh indices within a trial, by exchangeability. Cached repeats can be simulated for free. Write h=1−Σ√(P_i Q_i) for squared Hellinger distance in the affinity convention. The distance h_t from uniform satisfies

    h_t ≤ min{λ, λ²(2^(t−1)−1)} ≤ C min{Δ,2^t Δ²}.

Use total variation for the first bound and chi-squared divergence for the second. For t=n this is O(Δ²/ε), using ε=q+Δ and the smaller term. For every t≥1 and L=log₂(1/ε),

    h_t ≤ C' t Δ²/(ε L).

For t≥L use the full trial bound. For t<L use that 2^t/t is nondecreasing on positive integers, with 2^floor(L)/floor(L)≤2/(ε L).

An arbitrary strategy using at most C₀ reads can be simulated from C₀ complete trials, giving transcript distance at most C₀ h_n. For precommitted sizes, induction on remaining budget gives distance at most C₀ max_t h_t/t. Indeed at a history and a chosen t, affinity is the sum over next observations of their geometric mean masses times the continuation affinities. The total loss is at most h_t plus the largest continuation loss. Private random choices can be shared. The bound includes policies that decide whether to launch another trial based on all previous observations. Both errors ≤1/4 require total variation at least 1/2, hence h≥1/8 by Cauchy. The two lower bounds follow.

## Fixed number of trials with a per-trial limit

Now allow k distinct reads per trial on each of B trials, without transferring unused capacity. **There is exactly no minimax gain from adaptivity.** The equivalent experiment is to observe B iid hit counts among k coordinates sampled uniformly without replacement afresh each trial. Under the null u_j=binom(k,j)2^−k. Under the alternative the count law belongs to the convex polytope Q,

    v_j = Σ_w p_w binom(w,j) binom(n−w,k−j) / binom(n,k),
    Σ p_w=1,  p_w≥0,  Σ w p_w=n/2,  p_0≥ε.

For any alternative, uniform sampling gives this experiment. Conversely every feasible p is realized by choosing a uniform subset at its count. For exchangeable laws, ordered streams of k answers simulate arbitrary adaptive choices of distinct indices, with repeats cached. Conditional on count the order is uniform, independent of hypothesis. This proves equivalence for the minimax decision. It does not assert equivalence for inference about labeled branches.

For exact finite risk one may use one rejection probability per histogram of B counts, requiring its expectation under u to be at most 1/4 and under every v in Q at least 3/4. These are multinomial expectations and a continuum of linear constraints. A simpler constant-factor characterization uses

    ρ=max_{v in Q} Σ_j √(u_j v_j).

If ρ=1 testing is impossible. Otherwise the minimum B lies between ceil(ln(4/3)/(−2 ln ρ)) and ceil(ln 4/(−ln ρ)). The lower bound follows by testing an affinity maximizer v* alone and using TV≤√(1−ρ^(2B)). For the upper bound reject for product likelihood ratio v*/u at least one. The square-root moment under the null is ρ^B. Under any alternative the inverse square-root moment is at most ρ^B because differentiating affinity along the segment from v* to v gives Σ v_j√(u_j/v*_j)≤ρ. A zero coordinate of v* vanishes throughout Q, since mixing in positive mass there would improve affinity at order √t. Omit such coordinates from this last sum. Apply Markov to both errors. This is the discrete affinity test of [Goldenshluger, Juditsky and Nemirovski](https://arxiv.org/pdf/1311.6765).

For fixed k≥2 put r=floor(k/2). The scale of the detection threshold is

    Θ_k(n^−r + B^−1/2).

This means impossibility below a small constant times the display and sufficiency above a large constant times it, within the feasible ε interval. The first obstruction follows from F130 applied to all k-subsets. A symmetrized matching law has count distribution u. The second follows from B h_k and the mixture above. For sufficiency, draw two independent uniform subsets among sets of size at most r and inspect the parity sign of their symmetric difference. This uses at most k reads. Conditional on the full trial the expected sign is the square of the average of those characters, hence nonnegative and one on all failure. Its null mean is 1/Σ_{j≤r} binom(n,j). Testing the empirical mean with a midpoint threshold and variance ≤1 proves the claim. One can simulate this statistic from a uniform k-subset by first drawing just the random size of the difference and taking that many random sampled coordinates.

## Evidence and scope

Sol trials independently obtained the fixed-k exchangeability reduction, finite program and affinity characterization. The total-cost extension uses a distinct early stopping argument. Compare [Hellerstein et al. on stochastic Boolean evaluation](https://arxiv.org/abs/2208.03810), where the objective concerns evaluation costs under a specified law. Here a test for an unknown law can reject on budget exhaustion. The fixed-cap and paid-read theorems concern different experimental designs.

Python 3.13.12, python3.13 -B check.py. Exact binomial calculations with hard cap 4B (using the binomial lower tail for fewer than B successes in 4B independent fair bits as an overflow bound). For n=16, ε=1/32, B=128 and reject at two empty trials, null error ≤0.000002 and worst miss ≤0.088133. For n=8, ε=1/128, B=2048 and reject at twelve, errors ≤0.111501 and ≤0.126022. Tested mixture identities and a seven-branch alternative with 1/8 all zeros invisible to every pair check. Charged 9396 of 220000. Inference costs unknown. Manifest 0200184810bf99b1edadbe540e8bd8abe7745b39e223ae152d40f94f35a8884b. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

None of these guarantees validates iid trials from a reused development environment. How much of the gain survives if checks must be requested in parallel batches with only a bounded number of feedback rounds?

