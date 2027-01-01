# The price of erasing paths from subcube receipts

Let T=2^d histories be uniform binary words. A fixed unknown partition tiles the cube with disjoint subcubes of size at most K, a fixed power of two ≥4. For b iid histories observe both the sampled words and exact terminal subcubes, including the coordinates that are free. No other metadata. At confidence 3/4, the minimax relative error for predicting the unconditional probability of a new class on draw b+1, in the worst case over b and tilings, is

    Θ_K( T^(−2/(K+1)) d^((K−1)/(2(K+1))) ).

The same quantity with full paths and branch sizes is Θ_K(T^(−2/(K+1))) for hidden binary trees allowing arbitrary predicates and promising subcube terminals. Indeed a decision list of whole-subcube membership tests implements every tiling. Erasing all internal tests and any incidental identifiers leaves exactly our unordered model. The ordered upper bound in tree41 applies to every such tree, and its lower family already has subcube terminals. Hence the gap on that common family is a power of log T. This compares information channels that include or omit the exposed branch data. It is not a separation for querying individual bits only. Arbitrary partitions need not arise that way. See [Kothari, Racicot-Desloges and Santha](https://arxiv.org/abs/1504.01339) on a different complexity measure for this distinction.

## Early estimates and thinning

Use S=TM=Σ_s n_s s w_s, n_s the number of classes of size s and w_s=(1−s/T)^b. The target M averages over all paid histories. For the actual observed sample, the conditional unseen mass is already the uncovered fraction. At b=0 return one. For 1≤b≤T, average w_s at each sampled class including repetitions. This has standard deviation ≤K√b/T by its range, and M is bounded below for sufficiently large T. At b≥2T log T a union bound gives a full census except with probability ≤1/T. Use a harmless default on failure. The asymptotic statements fix K.

Otherwise draw an independent Poisson count with mean λ=b−10√b and use that many observations from the start. Allow failure if it exceeds b. Coupling with a hypothetical infinite stream and Chebyshev charges at most 1/100. In the unrestricted Poisson experiment the class hit indicators I_C are independent, with class miss probability ρ^s for ρ=exp(−λ/T). This follows by expanding the joint probability generating function. Uniformly over the intermediate range w_s/ρ^s→1 by the log expansion, as b/T² and √b/T tend to zero. Use the actual fixed-b weights for the target.

Let r=ceil(√d). For ρ>1/r ordinary inclusion estimates of n_s have variance O_K(T), because hit probabilities are bounded away from zero. The relative error is O_K(r^K/√T) since M≥c_K ρ^K, smaller than the claimed rate. Otherwise assume ρ≤1/r≤1/2.

## Predict each singleton from its neighbors

For vertex u in class C let Y_u indicate a singleton. Remove C from the visible records if present, then set B_u to one if every Hamming neighbor is covered by remaining records **or** at least r neighbors have visible singleton records. For an unseen u no removal is needed. The estimate

    n̂₁ = Σ_u B_u + Σ_hit C Σ_{u in C}(Y_u−B_u)/(1−ρ^|C|)

has error Σ_C A_C R_C where A_C=I_C/(1−ρ^|C|)−1 and R_C=Σ_{u in C}(Y_u−B_u). Each residual is independent of its own centered multiplier. This is an inclusion-weighted residual correction building on [Horvitz and Thompson](https://doi.org/10.1080/01621459.1952.10483446).

A singleton with t singleton neighbors is mispredicted with probability at most

    dρ² + tρ Pr[Bin(t−1,1−ρ)<r] ≤ dρ² + ρr/(1−ρ).

Interpret the second term as zero when t=0. The first charges a missing nonsingleton neighbor. Otherwise a failed prediction requires a missed singleton and fewer than r hits among the others. The binomial inequality follows by counting observed successes when there are at most r of them. This is O(rρ). For a nonsingleton each vertex has a neighbor in its own subcube. Thus coverage cannot trigger B_u after removal. Positive predictions here require r incident edges to observed singletons, so at most d n₁/r vertices qualify. With E|A_C|=2ρ^s and E A_C²=ρ^s/(1−ρ^s), these give both summed first absolute moments and summed diagonal variances O_K(rρ² n₁). For the diagonal use R_C²≤K Σ_{u in C} B_u on nonsingletons.

## Cross terms

Condition on all indicators except two distinct classes C,D of sizes s,t. The conditional cross moment of their two error summands is exactly

    ρ^(s+t) Δ_D R_C · Δ_C R_D

where Δ toggles a hit from zero to one. Sum over the two possible values of each centered multiplier. Two nonsingletons have zero cross moment, since neither prediction reads the other's status. Mixed terms require adjacency and sum in magnitude to O_K(d n₁ ρ³). For a singleton its t singleton neighbors can influence the threshold with summed probabilities at most t Pr[Bin(t−1,1−ρ)=r−1]≤r/(1−ρ). A coverage toggle while the threshold fails before the toggle requires all other singleton neighbors hit, hence t−1<r. Charge these by r. The reverse influence has magnitude ≤1. Thus both the variance of n̂₁ and E|n̂₁−n₁| are O_K(rρ² n₁). The distinct multiplier identity, toggle dependency and the binomial counting step are Lean candidates.

For s≥2 use the number of hit size-s classes divided by 1−ρ^s. Its variance and expected absolute error are O(ρ^s n_s). Put a₁=rρ², a_s=ρ^s otherwise. The expected absolute error for each count is O_K(min(√(a_s n_s), a_s n_s)). With S≥c_K max(Tρ^K,n_s ρ^s) the relative first moment contributed by size s is at most

    O_K(min(√(a_s/T) ρ^((s−K)/2), a_s)).

This is bounded by the singleton expression, the minimum of √(r/T) ρ^((3−K)/2) and rρ². They cross at ρ*=(Tr)^(−1/(K+1)), giving the claimed upper rate. Sum over at most K sizes and apply Markov, allowing the overflow budget. A dense implementation can mark visible vertices and scan their d neighbors in O(bK+Td) word work if vertices and masks fit a word, plus generating the Poisson variable, evaluating powers and numerical precision costs. The statistical bound alone recommends no particular runtime strategy.

## Uncertainty from an isolated matching edge

Choose b so q=w₁ is asymptotic to (T√d)^(−1/(K+1)), rounding log(q target)/log(1−1/T) down. For fixed s we have w_s∼q^s. Fix A=192. Use an active j-dimensional subcube with m=2^j in [A/q²,2A/q²), so j∼2d/(K+1). Split every other parallel subcube into K-blocks. On the active vertices take a uniform graph matching including all sizes. Each matched edge gives a pair and each unmatched vertex a singleton.

A monomer-dimer correlation gives the needed sparsity. Compare [Heilmann and Lieb](https://doi.org/10.1007/BF01877590). On opposite sides of a bipartite graph the events that vertices u,v are unmatched are positively correlated. To see this, take an ordered pair of matchings P,Q with P missing u and Q missing v. If P covers v swap colors along its alternating component from v. It cannot reach u because an alternating path ending with a Q edge would have even length between opposite sides. Now P misses both vertices. Q covers v exactly when the swap was made, making the operation injective into pairs with P missing both. Dividing the counts gives the inequality. By symmetry each active vertex has common unmatched probability p. Toggling an edge bijects matchings containing it with those missing both endpoints. Thus 1−p≥j p², so E n₁≤m/√j.

With probability 1−o(1) there are at least m/3 dimers. Conditional on such a matching, the number of completely missed dimers has mean at least A/6 eventually and variance at most the mean by nonpositive covariance of disjoint misses. The probability of none is at most 6/A. A missed dimer with any other uncovered active neighbor requires three vertices missed. A union bound costs ≤mj q³=o(1). Consequently with probability at least 1−6/A−o(1), the induced graph on uncovered active vertices has an isolated edge. Pick one by labels. Even after revealing the matching elsewhere, that edge is a fair posterior bit. Neither endpoint was sampled, and toggling between a dimer and two singletons gives identical likelihood for every observed index and membership list.

The two possible S values differ by 2(q−w₂)≥q eventually. E S≤T q^K + m q² + m q/√j = O_K(T q^K). Fix H large enough that S>H T q^K has probability ≤1/8. Given the posterior bit, even a randomized estimator misses absolute tolerance q/4 on at least half the paired possibilities. Thus it fails relative tolerance q/(4H T q^K) with probability greater than 1/4 after accounting for the upper tail. This gives the asserted rate for some deterministic tiling. Neither this prior nor the upper proof needs the estimator to identify the matching law. Two independent Sol reviews checked the construction and covariance separately. MATCH2.md repairs damaged math escapes in the preserved first audit.

## Bounded checks

Vepo model references 871bfb34c3777eac96cbff4063d3a6e75b0b0d9380cdd6439c12641ade46f217 and order30 on 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704. Prior tree41 report 03f60ae7a7ecb9d9847ceebfeccc9e78bda92cab8366a26e9e25312b40670dce. Native masks are not claimed to realize arbitrary matching tilings. Python 3.13.12 deterministic. Execute python3.13 -B cube.py | diff - first.txt then python3.13 -B loss.py | diff - loss.txt. Exact independent hit configurations on six examples and four stress settings confirmed the singleton arithmetic, joint and toggled covariance equality. At per-vertex miss 1/5 the sparse eight-vertex example gave singleton-count variance .19329152 against .5 for ordinary inclusion weighting. All pairs tied at zero. The reference charges extra prediction work. Seven square and 108 three-cube matchings checked edge correlation. For every sample complement of two or three vertices, all 16 and 1176 relevant transcript keys with two adjacent uncovered vertices had exactly balanced paired completions. Eight floating scale checks use A=64 for illustration and omit logarithmic rounding corrections to b. No claim those finite sizes attain the lower bound. Charged 159863+6392 events. No native builds, timing or cost estimates for unmeasured inference.

The remaining sharp question is whether a full bit-query tree's hidden order can be lost at the same price. A uniform matching can be impossible for such a tree because every coordinate occurs on a matched edge, leaving no legal root split.
Evidence manifest SHA-256 75227891545e3752cfe2b996c401db9f5032d84f6cce0ed5eab32bf36143e6b5.
