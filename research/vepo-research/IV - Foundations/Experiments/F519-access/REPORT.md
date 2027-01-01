# How many trial results must be read to compute the signed statistic?

Saved 761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 825fc65018c111cd43d0f6bc1b23b387d7e8272319de31cab5a50b7ddc9e21e1.

F518, n=8 k=4. N=8^d signs y fixed in advance, A=(J/2−I)^{⊗d}, B=2^d A with entries ±1. To estimate the centered spectral score

    Q(y)= yᵀ A y/[N(1+3^d)]

unbiasedly on every y with second moment ≤4, the optimal hard query cap is of order W=4^d/(1+3^d) without feedback. Even with arbitrary feedback it lies between cW/√d and C W. Thus the exponential base is 4/3. This is the cost of estimating this statistic on a fixed tape. It does not prove the same requirement for estimating a population parameter with a different score.

## Upper

Draw s independent uniform indices with replacement. Buy each distinct trial once. Average W B_{ij} y_i y_j over unordered pairs of draw positions, including coincidences of their indices. Expectation is Q. Disjoint pairs of draws are independent. The common-index covariance is at most

    ||Ay||² / [N(1+3^d)²] ≤ 1,

by conditioning on the shared draw. A pair has variance ≤W². Thus variance is ≤4/s+2W²/(s(s−1)). Taking s=ceil(2W)+1 gives second moment ≤4 since |Q|≤1. This costs O(d s²) elementary symbol comparisons with direct accumulation.

## Lower

Let the tape be independent fair signs. Write F=∑_{i<j} B_{ij}y_i y_j. For an estimator Z unbiased everywhere,

    E Z F = E Q F = W(1−1/N).

Condition on the transcript, including private randomness. Unqueried coordinates remain independent and fair. Assume distinct queries by caching, padding to s≤N as needed. The projected F is

    ∑_{j=1}^s y_{i_j} ∑_{k<j} B_{i_j i_k} y_{i_k}.

This is a martingale sum. With predetermined indices its second moment is binom(s,2), so Cauchy proves s=Ω(W). For adaptive selection, at each j the inner sum with a fixed candidate i is subgaussian with proxy j−1 by predictable fair signs. Integrating the union tail over N possible rows bounds the expected square of the maximum by 2(j−1)(ln(2N)+1). Orthogonality of outer increments and Cauchy give the claimed lower bound. Sol obtained this argument independently using the derivative at Gaussian independence.

[Aaronson and Ambainis](https://arxiv.org/pdf/1411.5729) analyze sampling of bounded block-multilinear polynomials and Forrelation. The statistic here has a nonorthogonal product kernel from a source ambiguity program and a smaller query exponent than the generic degree-two estimate. No priority claim. Python3.13.12 -B offline.py reproduces first.txt. Presummed charge 324384 per pass, 648768 including replay. At d=1 all signs and all unordered triples with multiplicity give worst second moment 17/24. Formula checks through d=80. Columns d,N,s,ceil(W²), the latter a single-pair averaging scale. Inference unknown. Next ask whether bias tolerance on the order of the inherent ambiguity eliminates the lower bound.
