# The sharp cost of partial observations is the price of a full failure count

Use n binary outcomes per iid trial. The null is uniform. Alternatives have fair marginals and all-zero probability ≥ε, where q=2^−n<ε≤1/2. Randomized tests must have each error ≤1/4. As in F132 we pay one per bit read, at most R global batches, and may reuse partial observations across batches. Let C* be the smallest hard read cap. Put Δ=ε−q, L=ceil(log₂(1/ε)). Define

    D_1(s)=s, D_r(0)=0,
    D_r(s)=min_{1≤b≤s} [ b + 2^−b D_{r−1}(s−b) ].

Let B*(q,ε) be the least number of iid Bernoulli observations needed to test q against ε with both errors ≤1/4. This is computable by an upper-tail test randomizing on one count.

**Theorem.** Uniformly over R≥1 and q<ε as ε→0,

    C* ~ D_R(L) B*(q,ε)
       ~ D_R(L) λ(q/ε)/ε.

Here λ(r) is the unique exposure t at which the minimax maximum error for Poisson(rt) versus Poisson(t) is 1/4, for 0≤r<1. It satisfies

    λ(0)=ln 3,        (1−r)² λ(r) → 4 Φ^−1(3/4)²   as r→1,

where Φ is the standard normal distribution function. This includes increases Δ arbitrarily small relative to q. The leading overhead is exactly the optimal expected number of fair bits to evaluate a failure on L coordinates within the round budget.

## Binomial comparison

Sol local_limit independently supplied the limiting curves. At fixed ratio limit r<1, if Bε→t>0 the two counts converge in total variation to the displayed Poisson laws. This follows directly by pointwise convergence of the masses and tightness, or [Le Cam's approximation](https://msp.org/pjm/1960/10-4/pjm-v10-n4-p11-p.pdf). Thus minimax risk converges. At r=0 equalizing errors gives risk 1/(1+exp(t)). At positive r<1 the risk decreases strictly and continuously from 1/2 to zero. Continuity follows by total variation, and the limit at infinity by a midpoint test.

For strictness, thin a larger exposure down to a smaller positive one, and use the smaller experiment's minimax test. A monotone threshold with boundary randomization equalizing errors is optimal by the likelihood ratio principle. The thinned rejection probability, as a function of the larger count, lies strictly between zero and one at all sufficiently large counts. Transfer a little null rejection probability from one such count to a larger one. This strictly improves power at fixed size by the strictly increasing likelihood ratio. Reducing rejection slightly now makes both errors strictly smaller than before.

At q/ε→1 use B Δ²/ε→c>0. The two binomial standard deviations are asymptotically equal and diverge. The equal-prior likelihood ratio cutoff divided by B is the mean of p over [q,ε] weighted by 1/[p(1−p)], by integration of the log odds. It differs from the midpoint by O(Δ²/ε) since the relative weight variation is O(Δ/ε). Hence the cutoff differs from the midpoint count by O(1). The central limit theorem gives both errors tending to Φ(−√c/2), sandwiching minimax risk between the average and maximum of the two errors. Likewise the Poisson likelihood threshold at exposure t is t(1−r)/ln(1/r), differing from the midpoint by O(t(1−r)²), giving the same limit at t(1−r)²→c. No bounded-mean Poisson approximation is invoked at tiny gaps. The strict crossings prove the displayed B* relation by taking subsequences, since λ is continuous for r<1. In particular B*=Θ(ε/Δ²). Multiplying B* by any fixed factor above or below one changes limiting risk strictly across 1/4 along every converging ratio subsequence.

## Achievability

For q/ε→0 use F132. Alternatively observe only t=min(n,L+ceil(√L)) coordinates and count trials where all t fail. Under the null their probability is o(ε). Under every alternative it is at least ε. For a positive ratio limit t=n eventually. Take (1+η)B* trials with any fixed η>0 and the randomized minimax threshold for the resulting binomial hypotheses. Its risk has strict slack along the subsequence, and monotonicity gives the same upper bound for the composite alternatives.

Evaluate all trials in parallel with the D_R(t) schedule. Stop each at the first batch revealing a hit. Under the null the sum of independent costs concentrates to relative o(1) since costs are at most t and t/√B*→0. Reject on prospective overflow, adding only o(1) to null error with a suitable vanishing relative cap margin. This cannot increase miss probability. Extending a last batch costs at most the extension times the average cost per coordinate, as its reach probability is smallest. Hence D_R(t)~D_R(L). Send η to zero.

## Simulating any adaptive policy

Take C asymptotic to a positive fixed multiple of D_R(L)B*. It suffices to exclude fixed factors less than one by monotonicity. A tempting contamination θ=Δ/(1−q) adds all-zero outcomes to fair bits to achieve exactly ε, but restoring marginal fairness in the ordinary trials can push that probability below the promise. Instead use

    θ=Δ/[1−(n+1)q].

With probability θ the trial is all zero and otherwise the bits are independent with success probability 1/[2(1−θ)]. This is well defined eventually and restores the required marginals. By Bernoulli's inequality its empty probability is

    θ+q(1−θ)(1−θ/(1−θ))^n ≥ q + θ[1−(n+1)q] = ε.

For simulation, replace the ordinary bits by fair ones at transcript total variation cost o(1). Reveal the mixture labels for this comparison only. Each ordinary read costs O(θ²) conditional KL, giving O(C Δ²)=O(L ε)=o(1). Let

    ℓ=L−ceil(4 log₂ L),     a=2^ℓ,     D=D_R(ℓ)~D_R(L).

Each trial is exchangeable and can be simulated as a stream in order of fresh reads, caching repeats. Preassign C streams by first use. In the simplified mixture, replace the first ℓ bits of every stream by a uniform prefix, preserving its conditional suffix law. This has o(1) total variation cost even if all C prefixes are exposed: the prefix chi-squared divergence from uniform is θ²(a−1), and C θ² a=O(L ε a)=o(1). The null already has uniform prefixes.

Suffixes of nonzero prefixes are just ordinary fair bits. After an all-zero prefix, the only information needed is whether the rest is identically zero. Conditional on this flag, the suffix has the same distribution under either hypothesis. The flag probabilities are

    p₀=a q,       p₁=a (ε+nqθ) / (1+θ(a−1)).

They follow by conditioning on the prefix whose alternative probability is [1+θ(a−1)]/a. We charge a flag only when ℓ bits have actually been reached, even if the policy is not yet inspecting any suffix. The simulator can generate flags from a common reservoir of iid draws as needed. A finite stock will suffice under both hypotheses.

### Number of flags

Ignore repeat reads. For each trial track a live prefix of d<ℓ zeros for r remaining global batches. Use the F132 potential

    U_r(d)=min(2^d,D_r(ℓ−d)/D),     U_0(d)=2^d.

It starts at one. Drop it to zero on any one or on reaching ℓ. Conditional on the past, current value is at most expected next value plus fresh batch cost divided by D, by the recurrence (idling can only increase value). A crossing batch has cost at least ℓ−d. Let N be the number of started trials, and Y the sum of final values for those ending before ℓ on zeros.

Use also W=2^d after d zeros and zero on a one, now updated **through** the first ℓ reads and frozen there, ignoring any remaining suffix. Under either simulated law prefixes are fair. This martingale starts at one, is bounded by a and has final sum Y+aH where H is the number of flags consumed. The conditional variance of a U update is bounded by the variance of the W update. For b noncrossing reads this follows from the common probability 2^−b of a nonzero value and the cap 2^(d+b). Crossing is deterministic for U. Conditional on the past, different trials use independent fresh prefix bits in a batch. Thus for each process the summed centered increments have second moment at most C a by telescoping the W second moments over C potential trials. New trials start deterministically conditional on the decisions. These estimates also hold when suffix answers influence which trials continue.

Consequently

    N−Y ≤ C/D + O_P(√(Ca)),     Y+aH−N = O_P(√(Ca)).

Since D²a/C=O(L ε a)=o(1), we may simulate from M=ceil((1+o(1)) C/(D a)) flags with overflow probability o(1) under both hypotheses by choosing a slowly vanishing positive margin. For example take relative margin (D²a/C)^(1/4). The count M diverges.

### Recover the binomial curve

The adjustment for fairness is harmless even at tiny gaps. Since θ=O(Δ),

    |p₁−a ε| ≤ O(a Δ (nq + a ε)) = o(a Δ).

Replacing p₁ by a ε for M draws costs o(1) in total variation by the KL bound M(p₁−aε)²/[a ε(1−aε)]=o(1). The reservoir test is now exactly a binomial comparison at rates a q and a ε, with the same ratio, both tending to zero. Conditional on a count the order can be regenerated uniformly. Its effective sample scaling M a ~ C/D is the one in the theorem. If C is a fixed factor less than D_R(L) B*, the binomial comparison has minimax error bounded strictly above 1/4 along any converging ratio subsequence. The simulator would give both errors at most 1/4+o(1), a contradiction. This proves the lower bound. It compares the full adaptive experiment against one explicit hard alternative, without requiring uniform simulation for all alternatives.

## Evidence and limits

Python 3.13.12, python3.13 -B verify.py then python3.13 -B tilt.py. Exact rational randomized thresholds and minimum sample sizes B* were 36, 273, 696, 1161, 4158 for (n,ε)=(10,1/32),(9,1/128),(8,1/128),(7,3/256),(7,5/512). The corresponding B*ε values were 1.125, 2.1328125, 5.4375, 13.60546875, 40.60546875. Numerical Poisson roots were approximately 1.134, 2.137, 5.489, 13.717, 40.822. These are finite comparisons, not certified root intervals. The first script also checks prefix algebra for the uncorrected simplified mixture. The second checks the necessary fairness correction including Δ=q⁴ and n up to 128, correcting the initial outline before any claim of feasibility. Charged 30490+2724 under 220000 structural steps. Inference costs unknown. Manifest 66578a396e4f65e052c411f1c6ecb6fa7aa2d100afbbfdd11e6a5582b423a6f9. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

The binomial and Poisson asymptotics are classical. The substantive reduction is the uniform information bound on the number of surviving prefixes available to an arbitrary feedback policy and the resulting simulation, extending F132 beyond the rare regime. Can this be implemented with exact risk and cost certificates at moderate sizes on immutable Vepo histories?

