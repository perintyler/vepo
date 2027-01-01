# Exact leading price of feedback rounds in a reliability audit

Each fresh iid trial has n≥2 binary outcomes. The null is uniform. The alternative is any fixed law with fair marginals and probability at least ε of all zeros. Put q=2^−n, q<ε≤1/2, Δ=ε−q, L=ceil(log₂(1/ε)). A bit read costs one. R≥1 global batches are allowed. Decisions inside a batch are made before seeing its answers. Unlimited trials, revisits, shared randomness and dependence on all earlier results are allowed. Find the least hard budget C for a randomized test with both errors at most 1/4.

Let D_R(s) be the minimum expected cost to check s fair independent bits in at most R batches, stopping as soon as one is seen. The only continuing history is all zeros, so

    D_1(s)=s,     D_R(0)=0,
    D_R(s)=min_{1≤b≤s} [ b + 2^−b D_{R−1}(s−b) ].

**Theorem.** Uniformly,

    C = Θ(D_R(L) ε/Δ²).

Moreover as ε→0 and q/ε→0,

    C = (ln 3 + o(1)) D_R(L)/ε,

uniformly over R. In particular each extra round takes approximately one binary logarithm of the overhead until it is bounded. The constant ln 3 allows randomized use of the false alarm budget. This is a statistical guarantee conditional on fresh trials and perfect observations.

## The overhead function

Truncating schedules and extending the last batch show that increments of D_R in s lie between zero and one. In fact for t≥s≥1,

    D_R(t) ≤ D_R(s)(1+2(t−s)/s).

If the final batch has length at least s/2 its probability of being reached is at most 2D_R(s)/s. Otherwise it is reached with probability ≤2^(−s/2)≤2/s. Append the extra reads there.

Writing A=D_{R−1}(s) gives

    max(1,log₂ A) ≤ D_R(s) ≤ log₂ A + 2     (s≥1, R≥2).

For the upper bound take b=max(1,ceil(log₂ A)). For the lower use b+2^−b(A−b)≥log₂ A, since b 2^−b≤1/2 and the minimum over real x of x + A 2^−x exceeds log₂ A + 1/2. For example iterating x↦max(1,log₂ x) starting at s gives an underestimate with additive error ≤5 uniformly, by log₂(x+5)≤log₂ x+log₂ 6 for x≥1.

## Achievability

Take t=min(n,L+1). Test using a count of all-zero results on t coordinates per trial as in F131. Null rate is at most ε/2 unless t=n, and alternative rate is at least ε. A midpoint threshold with B=ceil(256ε/Δ²) trials gives both errors ≤1/16 by Chebyshev. Execute the D_R(t) schedule on each trial in parallel, dropping hit trials. Reject if the next batch exceeds a total cap ceil(8 B D_R(t)). By Markov this adds at most 1/8 to the null error and cannot increase the miss probability.

For the sharp regime take t=min(n,L+ceil(√L)). Then 2^−t=o(ε) and D_R(t)~D_R(L). Use B=ceil((ln 3+o(1))/ε) trials. Under the null, a single all-zero observation occurs anywhere with probability ≤B 2^−t=o(1). With a cap (1+o(1))B D_R(t) the chance of overflow is also o(1), since costs are independent, bounded by t, and t/√B→0. For instance allow an excess B^(3/4)t. Reject on either event. Independently reject with probability 1/4−o(1) using slack sufficient for these two errors. Then the worst miss is at most (3/4+o(1))(1−ε)^B. Choose the positive vanishing excess in B large enough to ensure ≤1/4. More explicitly one can upper bound the two null events by η=ceil(2/ε)2^−t+√ε, use initial rejection 1/4−η and take B=ceil(ln(3+4η)/ε), eventually between 1/ε and 2/ε.

## A lower bound for all parameters

For ε≥1/8 the overhead is bounded and F131 suffices. Otherwise use the F131 alternative mixing uniform with a common fair bit of weight λ=Δ/(1/2−q)≤4Δ<1/2.

Sol batch_testing gave the following reduction. Label trials by first use, resolving ties deterministically. Preassign C independent vectors and condition on the private seed. For a given transcript, the consistent arrays form a product of cylinders, one per trial. Indeed every such array recreates every decision. Thus the log likelihood ratio is a sum of trial terms. Freeze all but one vector under the null. That trial now sees a deterministic local tree with at most R batches, and the conditional expectation of its log null-to-alternative factor is precisely the divergence of the local transcript. This works because one fixed alternative is used for all the trees.

Ignore repeats. In a used local tree let s₀,s₁ be the total bits read on its two constant paths. The local null-to-alternative KL is

    −ln(1−λ) − Σ_{b=0,1} 2^(−s_b) ln(1+λ 2^(s_b−1)/(1−λ)).

Indeed any nonconstant transcript rules out the common bit. Splitting the first term equally, the contribution at depth s is O(min(λ,2^s λ²)) by ln(1+x)≥x−x²/2 and −ln(1−λ)≤λ/(1−λ). This is O(Δ²/ε) since s≤n and ε=q+Δ. For s<L, the sharper 2^s term gives

    O( D_R(s) Δ² / (D_R(L) ε) )

since D_R(L)≤D_R(s)+L−s and (1+L−s)2^(s−L) is bounded. For s≥L the same bound follows by monotonicity. The expected local cost under the null is at least D_R(s_b) separately for either b, counting only reads initiated along that constant prefix. Sum and unfreeze to bound total KL by O(C Δ²/(ε D_R(L))). Both errors ≤1/4 require divergence at least (ln 3)/2 by applying the decision map, proving the first converse.

## Sharp converse against arbitrary global allocation

Assume C=O(D_R(L)/ε), otherwise the claim follows along larger subsequences. Use a fixed alternative making a fresh trial identically zero with probability ε, otherwise filling it with independent bits of success probability 1/(2(1−ε)). This preserves fairness. For the lower bound we can replace this last probability by 1/2 at a cost o(1) in transcript total variation. Reveal the mixture labels for this comparison only. Each fresh ordinary read incurs conditional divergence O(ε²), hence O(C ε²)=o(1) overall. Write P for null and Q for this simplified contamination.

Put ℓ=L−ceil(4 log₂ L), eventually positive. Then D=D_R(ℓ)~D_R(L). Follow each started trial until it shows a one, ends, or is assigned enough reads to reach ℓ. In the last case stop tracking it **before** those answers. Let N be the number of started trials and let Y sum 2^d over trials ending with only zeros at depth d<ℓ. We show under P

    N−Y ≤ C/D + o_P(1/ε).

For a live all-zero prefix of depth d with r batches left, assign value

    U_r(d)=min(2^d,D_r(ℓ−d)/D)    for r≥1,      U_0(d)=2^d.

It begins at one. When b fresh reads are assigned, its expected next value plus b/D is at least its current value. If d+b≥ℓ drop the value to zero, using D_r(ℓ−d)≤b. Otherwise the expected next value is 2^−b U_{r−1}(d+b). For r≥2 apply the recurrence and the cap 2^d. For r=1 the expectation is 2^d. Idle rounds can only increase value. An immediate final stop can be treated as idling to the end. Start newly opened trials at the first round with their actual remaining r, where the initial cap is still one.

Sum over trials and rounds. The centered next-value fluctuations are martingale differences under the null, with variances adding across trials within a batch by conditional independence. To control their sum, use the fair martingale W starting at one in each trial, rising to 2^d after d zeros and falling to zero on a one, frozen just before any crossing of ℓ. For a noncrossing batch its conditional variance increment is 2^−b(1−2^−b) 4^(d+b), which dominates the corresponding fluctuation variance of U. Crossing and idle updates of U are deterministic given the past. For each of C potential trials, W≤2^ℓ, so expected summed variance is at most 2^ℓ per trial by telescoping second moments. Thus ε² times total variance is O(ε² C 2^ℓ)=o(1). Since final value is Y, the claim follows.

By cylinder factorization every started trial contributes at least ln(1−ε) to log(dQ/dP). A shallow all-zero trial contributes in addition ln(1+ε 2^d/(1−ε)). Thus with high P probability

    log(dQ/dP) ≥ −ε(N−Y) − o(1) ≥ −ε C/D − o(1).

For the first inequality use N≤C, ε² C=o(1), and the expected quadratic error O(ε² 2^ℓ E_P Y)=o(1) since Y is bounded by the sum of final W and E_P Y≤C. This high-probability estimate is needed because the null rejection region can itself depend on the allocation.

Integrate over null acceptance of probability at least 3/4. Its alternative probability is at least (3/4−o(1)) exp(−ε C/D−o(1))−o(1), including the tilt correction. Requiring this to be at most 1/4 gives the stated ln 3 lower constant.

## Evidence and limits

Independent Sol stopped_audit verified the sharp converse, distinguishing the frozen auxiliary martingale from the shallow final sum. It also observed the reach probability of the last batch is at most D_R(s)/s by averaging. Hence the overhead comparison above holds even with factor t/s. Inference costs unknown.

Compare [Malloy, Tang and Nowak on sequential search](https://arxiv.org/abs/1209.1380) and [Hellerstein et al. on adaptivity in evaluation](https://arxiv.org/abs/2208.03810). The issue here is testing a composite failure claim with arbitrary dependence within an alternative trial and an absolute global read cap. The all-zero exposure argument handles cross-trial allocation and gives a sharp leading constant for the rare regime. The exchangeability reduction of F131 for equal per-trial limits alone would not do that.

Python 3.13.12, python3.13 -B check.py. Evaluated exact rational schedules to s=128 and R=7. D_R(128) starts 128, 7.90625, 3.96875, 2.982421875. Exhaustive compositions agree through s=11. Checked overhead inequalities and the potential drift and conditional variance comparison on finite states through ℓ=32. Charged 110020 of 250000. Manifest 7842834cdfa6f143dabc2274defb7555f99dd04a29dbf2d49ff9a45367ab3501. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

What replaces ln 3 when the baseline failure q itself is comparable to ε? A promising approach is to simulate all adaptive transcripts by a fixed number of tests on the survivors of a deep prefix.

