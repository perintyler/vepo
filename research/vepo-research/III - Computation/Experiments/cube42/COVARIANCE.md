# Upper-bound review

The proposed estimator gives the conjectured upper exponent for fixed K≥4. Sharpness requires the separate lower bound.

Let q=exp(−λ/T) for the Poisson sample of mean λ, and let r=ceil(√d). Each class C of size s has independent hit indicator I_C with probability p_C=1−q^s. With the specified leave-one-class-out prediction B_u and singleton indicator Y_u, use

    n̂₁ = Σ_u B_u + Σ_{C hit} Σ_{u∈C}(Y_u−B_u)/p_C.

For an uncovered vertex the required class is already absent. For a covered vertex the receipt gives the cube to omit. A non-singleton vertex has an internal neighbor, so omitting its cube forces its coverage test to fail. This holds for every allowed size. Write R_C=Σ_{u∈C}(Y_u−B_u) and A_C=I_C/p_C−1. The error is the centered sum Σ_C A_C R_C.

Assume d≥4 and q≤1/√d. For a singleton with t singleton neighbors, its prediction is wrong with probability at most dq²+tq Pr[Bin(t−1,1−q)<r], with the second term zero at t=0. The first term is a union bound over non-singleton neighbors. The second takes a union bound over the choice of missed singleton neighbor and then requires failure of the threshold test on all other singleton neighbors. The binomial probability multiplied by t is O(r), using t≤4r directly and the exponential lower-tail bound for t>4r, since 1−q≥1/2. As E A_C²=q^s/p_C, singleton diagonal terms contribute O(rq²n₁). For non-singletons each positive prediction uses ≥r observed singleton neighbors, giving ≤dn₁/r positive predictions in every realization by counting edges. The inequality R_C²≤KΣ_{u∈C}B_u and q^s/p_C=O(q²) give a diagonal contribution O_K(rq²n₁).

Condition on all indicators outside distinct C,D. Their cross term equals

    q^(|C|+|D|) [R_C(I_D=1)−R_C(I_D=0)] [R_D(I_C=1)−R_D(I_C=0)].

Two non-singletons cannot change each other's predictions, which only read singleton hits. A mixed pair requires adjacency, has absolute contribution ≤Kq³, and there are ≤dn₁ such pairs. For a singleton u, its singleton neighbor can change the prediction through coverage while the threshold remains inactive only if t≤r. When all neighbors are covered after toggling that neighbor on, exactly t−1 singleton neighbors were observed before it, and t−1<r. The sum of probabilities of threshold influence over its t singleton edges is at most t Pr[Bin(t−1,1−q)=r−1]=O(r), by the same binomial estimate. The reverse influence has magnitude ≤1. Summing the cross terms thus gives O_K(rq²n₁). The resulting variance bound is O_K(rq²n₁).

The first absolute moment also satisfies E|n̂₁−n₁|=O_K(rq²n₁). Indeed, E|A_C|=2q^s and A_C is independent of R_C. Use the singleton misclassification probability O(rq) and the deterministic charging bound dn₁/r for non-singletons, and sum absolute moments. Cauchy–Schwarz gives the complementary O_K(q√(rn₁)) bound.

For s≥2, dividing the hit count by 1−q^s yields variance O(q^s n_s) and expected absolute error ≤2q^s n_s. Set a₁=rq² and a_s=q^s for the other sizes. The mean absolute count errors are O_K(min(√(a_s n_s),a_s n_s)). Use the exact fixed-sample weights w_s=(1−s/T)^b in the linear estimate of M=Σ_s s n_s w_s/T.

For T<b<T log(cT), draw N from Pois(λ), with λ=b−c₀√b, and take the first N observations if N≤b. Couple with an infinite sequence, so the unrestricted sample has the independent indicators above. For sufficiently large T, choosing the constant c₀ large gives an arbitrarily small constant overflow budget. Uniformly in this window w_s is comparable to q^s, since b/T² and (b−λ)/T tend to zero. Mass conservation gives M bounded below by a constant times max(q^K,n_s q^s/T) for every s. The relative first-moment contribution of size s is therefore at most a constant times

    min(√(a_s/T) q^((s−K)/2), a_s).

For the first entry, maximize q^s√(a_s n_s)/(TM) by using the two lower bounds on M, whose branches cross at n_s=Tq^(K−s). For the second entry, use the lower bound from size s alone. For s≥2 both entries are bounded by the corresponding singleton entries. The singleton entries are √(r/T) q^((3−K)/2) and rq². They cross at q=(Tr)^(−1/(K+1)), giving worst-case O_K(T^(−2/(K+1)) r^((K−1)/(K+1))). Markov's inequality converts the relative first moment to the stated fixed-confidence rate, with a constant budget for overflow.

For 1≤b≤T, estimate 1−M by the empirical mean of 1−w_s at sampled class sizes. Its standard deviation is O_K(√b/T) since summands are in [0,Kb/T], and M is bounded below for large T. For b=0 return 1. For T<b<T log(cT) and q>d^(−1/2), ordinary Poisson hit-count estimators have variance O_K(T) as their hit probabilities are bounded below. With M bounded below by a constant times d^(−K/2), the resulting O_K(T^(−1/2)d^(K/2)) relative error is smaller asymptotically for fixed K. At b≥T log(cT) a union bound gives probability ≥1−1/c that every vertex has been sampled, in which case class counts give the exact target. A fixed finite range of small T can be absorbed into the constants, with the trivial zero estimate ensuring relative error at most one whenever M is positive and also matching M=0.

Arithmetic precision, operation costs, and inference costs are unknown.
