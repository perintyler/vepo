# Receipt40 independent challenge

For each fixed K ≥ 2, the worst case over b and hidden partitions has relative error Ω_K(T^(−1/K)) at 3/4 confidence, even with full membership lists. For binary trees with exact paths, the K = 2 lower bound holds with every branch reachable.

## General partitions

Let q_k = (1−k/T)^b. Fix a sufficiently large constant A depending only on K, and take b = ⌊(T/K) log(T/(KA))⌋. Under H₀, choose the partition uniformly among those with n₁ singleton classes and n_K = (T−n₁)/K classes of size K. Choose n₁ congruent to T modulo K within K of A/q₁. Under H₁, use the same uniform construction with counts n₁+K and n_K−1. Occurrence names are fixed. Any class identifiers can be assigned canonically from membership or by independent random labeling with no leakage of unobserved class counts.

Conditional on the entire ordered sample, a transcript with s singleton lists and m size-K lists is precisely a requirement that those disjoint classes are present. The remaining names avoid the sample and may be partitioned arbitrarily with the remaining counts. Dividing the corresponding completion counts by the two total partition counts gives the likelihood ratio on the H₀ support

    P₁/P₀ = (Y/n_K) ∏_{i=1}^K (n₁+i)/(X+i),

where X = n₁−s and Y = n_K−m are the unseen class counts under H₀. The formula gives zero when Y = 0. In particular it accounts for all membership information and the sample's repeats.

Under H₀, E X = n₁q₁ → A and E Y = n_Kq_K → A. Indicators that disjoint classes are missed have nonpositive covariance since 1−(j+k)/T ≤ (1−j/T)(1−k/T). Each count therefore has variance at most its mean. For any fixed small δ > 0, choosing A sufficiently large makes the event X,Y ∈ [(1−δ)A,(1+δ)A] have probability at least 0.9 for all sufficiently large T. Also n₁^K/n_K → A^(K−1), since q_K/q₁^K → 1. Choose δ small depending on K and then A large enough that the likelihood ratio on this event is at least 0.9 for large T. The overlap of the two transcript laws is at least 0.81, so total variation is at most 0.19. Any test with both errors at most 1/4 would require total variation at least 1/2.

The two targets are deterministic under their respective hypotheses. Under H₀, M_b = (n₁q₁+Kn_Kq_K)/T = Θ_K(1/T). The increment under H₁ is K(q₁−q_K)/T = Θ_K(T^(−1−1/K)). Relative intervals of sufficiently small radius c_K T^(−1/K) are disjoint, so a uniformly successful estimator would supply the impossible test.

## Exact binary paths when K = 2

Take b = T. Fix a binary routing tree into N = ⌊T/2⌋ named pair gadgets and, for odd T, one leftover singleton. Its routing and named pairs may be public. Independently for each pair, a fair bit selects one terminal leaf for the pair or a binary split into two singleton leaves. All branches in the realized tree are reachable. A visited gadget reveals its bit even with just one report. Exact paths and full membership lists for visited gadgets provide no information about bits in gadgets receiving no sampled occurrence.

The count U of missed pairs has mean N(1−2/T)^T = Θ(T) and variance at most its mean by the covariance bound above. With probability tending to one, U ≥ cT for some absolute c > 0. Conditional on the sample and reports, the total number of splits is a known offset plus Bin(U,1/2). Its largest point probability is O(1/√U). Each split increments M_T by 2(q₁−q₂)/T = Θ(1/T). As M_T ≤ 1, an estimate with relative error at most a/√T can be correct only on target values lying within absolute distance a/√T of that estimate. These span O(a√T+1) atoms. For sufficiently small fixed a, posterior success is bounded below 3/4 after averaging over transcripts and any estimator randomness. Thus some fixed tree forces error Ω(T^(−1/2)).

## Scope and costs

The tree result assumes a hidden realized tree and access to its observed paths. Exposing the entire reachable leaf topology in advance would reveal the total leaf count, which with known T determines the K = 2 target exactly. The general partition lower bound does not transfer to K > 2 for strict binary trees by this argument. This challenge supplies lower bounds only. No computational tests were run. Inference usage and cost are unknown.
