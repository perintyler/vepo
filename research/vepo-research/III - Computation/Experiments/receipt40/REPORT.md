# Previously paid receipts change the marginal forecast

With independent uniform sampling of T named histories and a fixed maximum execution-class size K≥2, the minimax relative error at confidence 3/4 for the unconditional expected one-more novelty after b executions, worst over b, is Θ_K(T^(−1/K)). This requires **no additional oracle probes**. Only stable class identifiers, sizes and the original sampled indices are given. Even revealing every member of each hit class does not improve the worst-case rate over arbitrary hidden partitions. The upper bound also works with ordered traces. The matching lower bound here does not assume a binary path representation.

Use b fresh paid histories with replacement to estimate the expectation over random schedules of that length. Conditional on a particular supplied log, the actual remaining mass is exactly one minus the total fraction of histories in the distinct observed classes. Our target averages that random variable over schedules. Do not confuse it with an independent resource failure or the cost of acquiring the next revision. Exact class sizes are an assumption. Reconstructing them from recorded dependencies can be expensive. Reference released order30 on 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704 and Round 16 F41, verified 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Upper bound

For a class of size s let r_s=(1−s/T)^b, q=r_1 and F(s)=s r_s. Then S=TM=ΣF(s), where M is the probability that history b+1 reaches a previously unobserved class. Assume T>2K for asymptotics. For b=0 return one. For 1≤b<T average r_s over the b paid observations with repetitions. It has expectation M, range ≤bK/T by Bernoulli's inequality, and variance of the mean ≤bK²/(4T²). M≥(1−K/T)^T is bounded below for fixed K. Thus relative error O_K(1/√T) holds by Chebyshev.

At b≥T use [Horvitz and Thompson](https://www.tandfonline.com/doi/abs/10.1080/01621459.1952.10483446) inclusion weighting. If the observed sizes sum to T over distinct classes, output the exact census. Otherwise estimate S by Σ F(s)/(1−r_s) over distinct observed classes and divide by T. The unswitched S estimate is unbiased. The census switch can only decrease absolute error. Disjoint classes have nonpositive covariance of hit indicators, by comparing joint absence to independent absence. The variance before switching is at most

    Σ F(s)² r_s/(1−r_s) ≤ 2 q² S,

because r_s≤q^s, q≤1/e and s q^(2s−2)≤1. For S≤1/4 the probability of even one unseen class is ≤Σr_s≤S, so the census is exact with the required confidence. For S>1/4 Chebyshev gives relative error O(q/√S). If q≤T^(−1/K) this suffices. Otherwise b≤T log T/K and log(r_K/q^K)=O_K(b/T²), so S≥T r_K≥c_K T q^K. This gives the stated uniform upper bound, without knowing S. Store the observed class IDs with deduplication and their size histogram. Online preprocessing takes one identity update per observed history plus obtaining the IDs and sizes. Computing probabilities to the requested precision and reading memberships are extra. No claim that class identities are always available for free.

## Sharp lower bound

Use Sol's cleaner count construction from CHALLENGE.md. At b=floor((T/K) log(T/(KA))) for a sufficiently large K-dependent constant A, choose s congruent to T modulo K within K of A/q. Choose the hidden partition uniformly among s singleton and n=(T−s)/K size-K classes. Compare with s+K singleton and n−1 size-K classes. Use identifiers derived only from membership. Given any ordered sample, let X,Y be the counts of unseen singleton and large classes under the first hypothesis. The likelihood ratio second over first for the full observation, including all observed identities and membership lists, is

    (Y/n) ∏_{i=1}^K (s+i)/(X+i).

Indeed, the number of partitions of a fixed set into x singleton and y size-K classes is (x+Ky)!/(x! (K!)^y y!). The transcript fixes the observed classes, and any partition of remaining names with the specified counts is a completion. Divide each completion count by its total. Sampling the same ordered indices has the same probability in both experiments. This argument controls information leaked by the names, beyond aggregate frequencies.

E X→A and E Y→A. Variances are at most the means by the same absence inequality. Also s^K/n→A^(K−1). Choose δ small depending on K, then A sufficiently large. With probability ≥0.9 both X and Y are within δA of A, and on that event the ratio is ≥0.9 for sufficiently large T. The overlap is ≥0.81. Yet S tends to (K+1)A on the first law and differs by K(q−r_K)=Θ_K(T^(−1/K)) on the second. At a sufficiently small multiple of the proposed rate, relative intervals are disjoint, requiring total variation ≥1/2. This contradicts the overlap. The transcript counting identity and variance bound are Lean candidates. K=2 also admits the exact-path lower bound in the independent review via hidden split pairs.

## Evidence and position

Python 3.13.12 deterministic, python3.13 -B receipts.py | diff - first.txt and python3.13 -B early.py | diff - early.txt. Across seven tiny partitions at b=1 through 3T, exact occupancy-state summation checked the inclusion estimator expectation before switching and its variance bound. Five paired priors on up to six names matched the likelihood ratio for every sampled subset and compatible transcript. Four floating scale checks illustrate the means, without proving the limits. Six separate direct sequence families checked the early mean and variance. Charged 86717 + 8668 events. Fixed 25% error can fail with probability one on tiny examples, even with unbiased estimates. No finite uniform small constant, native timing, inference cost or new build claim.

Relative estimation of realized missing mass with unknown support has distinct impossibility results, e.g. [Mossel and Ohannessian](https://arxiv.org/abs/1503.03613). Here class sizes and previous receipts fundamentally change the observation model from margin39. The remaining question is whether the caller profits further from full ordered paths exposing the sizes of unobserved sibling subtrees.
Evidence manifest SHA-256 01b6f24068f045ff9dd1132fb8257d1391be39adb31265a8711dd770c125cfd6.
