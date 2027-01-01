# How much work buys R feedback rounds?

Use F261's alternating hidden chain. Each group has n named actions, N=2n. All schedule checks within a batch are chosen before any of its replies. Communication and local processing between batches are free. Let Q be the worst-case total number of checks. For every fixed R≥1, even with randomized strategies succeeding with probability ≥2/3 on uniform inputs, the optimal order of work is

    Θ_R(2^(N c_R) N^(−β_R)).

A deterministic strategy attaining this order recovers every input. The first four exponents are 1, 0.658929…, 0.509669…, 0.422229… (rounded). Thus a few rounds can exponentially reduce speculative work while still leaving exponential demand. This is an instance of [learning with limited rounds of adaptivity](https://proceedings.mlr.press/v65/agarwal17c.html) with an unordered prefix equality oracle in place of pairwise comparisons or arm samples.

## Finite bounds

Write B(n,k)=binom(n,ceil(k/2)) binom(n,floor(k/2)), and set the **cost** b(n,0)=0, b(n,k)=B(n,k) otherwise. Use zero threshold for n≤1. For n≥2 define

    T₁(n)=binom(2n,n−1)
    T_R(n)=min_{0≤t<n} max(b(n,t), T_{R−1}(n−t)).

Then T_R(n)/6 ≤ Q for the success criterion above. Work O(R T_R(n)) suffices with certainty.

To attain the upper bound, at each minimizing t query every candidate prefix at depths 1 through t from either end (use complements on the right). This learns t individual positions on each side, leaving equal group sizes n−t and possibly reversed group roles. Finish with the odd ranks in F261. Choose the smallest minimizer. For all large n it is at most ceil(n/2), uniformly in R≥2. Indeed B(n,ceil(n/2)) grows as 2^(2n H₂(1/4)+O(log n)), exceeding even T₁(floor(n/2))≤2^n. Larger t cannot improve the maximum since B increases to the center. Up to that depth consecutive B ratios going backwards are bounded away from one by the binomial ratios. The sum of layer sizes on both sides is O(b(n,t)), with small cases absorbed in the constant. The threshold never increases along the recursion.

For the lower bound first consider a single batch on a uniform word. If the algorithm has success 1/2+δ, swap consecutive positions within one group, corresponding to affected ranks k,k+1. Both paired words must be correct with probability at least 2δ. Hence they must give different transcripts with probability at least 2δ. Each word has chance at most p_k+p_{k+1} of hitting a queried prefix at either changed rank, using query densities as in F261. The weighted path cover proof therefore gives work at least δ T₁(n). This holds for any deterministic batch including an arbitrary decoder and side information independent of the unknown word.

Cap the algorithm at Q on every transcript, including infeasible ones. For R≥2 take j minimal positive with B(n,j)≥T_R(n). Such a j exists by considering t=n−1. Expose t=j−1 positions on each end to a simulator, answering the shallow queries correctly and every deeper query negatively. By the minimax definition T_{R−1}(n−t)≥T_R(n). Repeat until one batch remains, which gets real answers.

Conditioning on the previous simulator exposures and fixed coins leaves two uniform independent permutations in the remaining middle. Inconsistent queries have zero hit probability. A consistent query of relative rank k has hit probability 1/B(n,k), using the current group size. At a deep rank this is at most the reciprocal of the initial threshold. Importantly the batch is fixed **before** the new exposures. No conditioning on actual misses is used. The simulator and the real algorithm agree until a deep hit. A union bound over simulated queries charges at most their expected number divided by the initial threshold. In the final batch the same charge bounds the advantage over 1/2 by the previous paragraph. Summing costs gives success ≤1/2+Q/T_R(n). Sol round262 independently checked the coupling and specified the cap on impossible transcripts.

## Asymptotics

Set c₁=1, β₁=1/2. For R≥2 let c=c_{R−1}, β=β_{R−1}, and a be the unique root in (0,1/2) of the equation

    H₂(a)=(1−2a)c.

Use c_R=H₂(a) and β_R=1−H₂′(a)(1−β)/(H₂′(a)+2c). Indeed at t=aN+d log₂ N+O(1) Stirling gives log₂ B=N H₂(a)+(d H₂′(a)−1)log₂ N+O_R(1). Induction gives the other term's logarithm as (N−2aN)c−(2cd+β)log₂ N+O_R(1). Equalize with d=(1−β)/(H₂′(a)+2c). Rounding changes constants only. Larger t cannot decrease B and smaller t cannot decrease the residual threshold. The latter is nondecreasing in group size by induction using the same t in the smaller problem or its largest available value. This proves the formula.

In the iterated limit as R grows, c_R ∼ log₂ R/(2R). The c sequence decreases to zero by its recursion. Writing u=1/c, H₂(a)∼a log₂(1/a) implies a∼1/(u log₂ u) and hence Δu∼2/log₂ u. Thus u log₂ u has increments tending to 2, which gives the equivalent. This limit for the coefficients alone cannot justify substituting a growing R into a fixed-R estimate.

## Evidence and limitation

Run python3.13 -B rounds.py here with combined output. Expect nonzero exit at the registered 550000 guard and a path-dependent traceback. No retry in this cycle. Distinct transcripts for all words at n=2…5 and R=1…4, including all 14400 words at n=5. All 3854 conditional frequencies checked at n=4 agree. Finite threshold and constructive cost checks finished through n=192 and R=12. At n=192,R=2 the optimal threshold peels 66 positions per end and has log₂ value 247.6728. The extra numerical recursion printed through R=1000 before the guard interrupted the extension to 10000. No completed 10000-round computation claimed. Future runs should reserve the full bisection loop cost before starting. The theorem above uses no numerical extrapolation. Inference unknown. EVIDENCE.sha256 digest 8be80a061c54695ae4af526d98485e1706529b6d65238ea999d5611090f2ae95. Saved 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged.

Next find the work exponent when R is proportional to n. A single rare hit is then too weak a lower bound. How many deep hits must occur in a successful transcript?
