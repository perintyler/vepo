# Exact robust capacity when every pair looks independent along the tree

Consider the F123 setting. Choose any finite tree of height T, with total length C≤Z exp(T), all leaves at depth T. Write p=exp(−T). Each leaf hit is Bernoulli of bias p. Correlation of a pair is R_T(s)=(exp(s)−1)/(exp(T)−1) where s is their common path length. Thus every one- and two-leaf law agrees with independent arc survival. The adversary may choose all higher dependences. No internal states are being tested. F(T,Z) is the least worst-case all-miss probability over designs, taking an infimum.

**Theorem.** Jointly as T,Z→∞,

    Z F(T,Z) → 1/λ ≈ 4.14135267,

where λ=a(1−a) and a∈(1/2,2/3) solves ln(8a/(1−a))=1/(1−a).

F123 achieved this upper constant by weighted second moments. Its balanced construction uses groups of order exp(T/3) leaves costing o(exp(T)), so the rounding loss vanishes also in the joint limit. We prove a matching adverse law for every design. All pair constraints below hold exactly at finite parameters once the stated size conditions are met.

## Replicated small components

Consider finitely many fixed component types j, with n_j copies each and n_j p/Z→α_j∈(0,∞). Within a component of type j each leaf has bias p_j with p_j/p→b_j∈(0,∞), and correlation matrix R_j given by a tree with increasing levels from zero to one. Different leaves have correlation less than one. After splitting off zero-correlation components, suppose the first common correlation level is positive in every nonsingleton type. Across components every pair is independent. Define

    S = Σ_j n_j p_j/(1−p_j) · cap(R_j),     cap(R)=1ᵀR^−1 1.

For any fixed 0<ε<1 we can put probability at least (1−ε)/(1+S) on no hits for all sufficiently large parameters along such a sequence.

For each type use nonempty patterns consisting of all descendants of one tree node. Contract equal internal levels. Let columns of A_j be their indicators, and l the vector of positive correlation increments from the parent level, using zero before the top. Then A_j l=1 and R_j=A_j diag(l) A_jᵀ. Every singleton occurs as a column, so R_j is positive definite. Assign pattern probabilities

    p_j(1−p_j) l + p_j² e_top,

where e_top places mass on the full component. Use the rest for no hit. These probabilities sum to at most one for small p since the types are fixed, and realize the required within-component first and second moments. Each nonempty category has probability of order p.

Let K denote the integer vector of counts of these categories by type. We need mean μ given by multiplying the individual probabilities by n_j, and, with A block diagonal from A_j,

    E AK = u = Aμ,     Cov(AK) = C₀ = diag_j(n_j p_j(1−p_j) R_j).

Indeed distribute category assignments uniformly over copies of each type, independently between types conditional on K. Individual copy moments are correct by the count means. In each projected second moment for the same type, subtract the same-copy terms and divide by n_j(n_j−1) to get cross-copy pair independence. Different types use the off-diagonal zero covariances. Pair independence does not require independent component vectors.

Put w=(1−ε)/(1+S). Give K=0 mass w. For the remaining law require count mean μ/(1−w) and projected covariance

    B=C₀/(1−w)−w uuᵀ/(1−w)².

Since uᵀ C₀^−1 u=S and wS/(1−w)≤1−ε, eigenvalues of B are bounded above and below by positive multiples of Z. With the right inverse R=Aᵀ(AAᵀ)^−1 lift to count covariance H=R B Rᵀ+Z Π, where Π is the orthogonal projection onto the kernel of A. H has the same eigenvalue order.

Here is an explicit integer realization. Around the required count mean take a bounded centered vector with covariance H−I, for instance its positive square root times independent uniform signs. Round each coordinate independently conditional on this vector, preserving that coordinate's mean using the two adjacent integers. This adds diagonal covariance with entries d_i≤1/4. Finally add independent integer noise of mean zero and variance 1−d_i per coordinate, using ±1 or zero. All counts stay within O(√Z) of their required means, which are Θ(Z), while available copies per type are Θ(Z/p). Thus counts are nonnegative and fit. The required covariance is exact.

Sol paired_blocks independently gave the projected-moment argument with a dense lattice convex hull for the final step. Sol tree_lift caught that a lemma only for one common bias would be insufficient below. The version above allows different fixed limiting bias ratios and needs no post hoc correction by a common gate.

## Reduce arbitrary trees to rounded suffixes

Fix a large H<T. Let r=R_T(T−H). Split the desired correlation into two laws, both of bias p. With probability r use a random cut from the F123 distribution conditional on depth ≤T−H. Give each resulting block an independent Bernoulli bit shared by that block. This accounts for min(r,R_T(s)) of each correlation. With remaining probability 1−r use the suffix forest of height H obtained by deleting the first T−H units, rooted freely. Its desired correlation is

    (R_T(s)−r)_+/(1−r) = R_H((s−T+H)_+).

Only correlations change. The required marginal remains p. We may ignore any all-miss contribution of the first law when bounding from below.

Round every suffix correlation level to a mesh Δ=1/k, using one common uniform phase for unbiased monotone rounding. That is, send v to Δ floor(v/Δ+U), U uniform on [0,1). Endpoints are fixed. Contract zero lengths and identify identical leaves, copying back their bits later. Averaging the conditional laws restores each correlation exactly. Let C′ denote the rounded forest cost in the inverse coordinate s(v)=ln(1+(exp(H)−1)v). Then

    E C′ ≤ (1+(exp(H)−1)Δ) C.

Indeed in a binary resolution the total is H plus the sum over forks of H−s(v), including zero-depth independent starts. A tip merge at full height contributes zero. Each remaining-height term is the integral of s′ from v to one. In linear interpolation to the two adjacent mesh points, the part beyond the cell is unchanged. In the cell, the mean integration length is unchanged, and the derivative ratio there is at most 1+(exp(H)−1)Δ. The suffix work before rounding is at most C.

## Uniform control of large or rare components

Fix H,Δ. Every distinct rounded leaf has a terminal arc of length at least l₀=H−s(1−Δ)>0. Zero-correlation components start separately. Every nonsingleton component has all its correlations ≥Δ. Its matrix R has a positive vector R^−1 1. To see this, start with the diagonal of positive terminal increments and add each positive internal increment on a subtree as a constant rank-one update, bottom up. At each update the inverse times ones within the updated block is rescaled by a positive scalar, by the rank-one inverse identity.

Consequently F123's optimized nonnegative second-moment bound at height H gives

    Σ_components cap(R) ≤ (1−exp(−H)) (λ+o_H(1)) C′ = L_H C′.

For clarity, the height-H covariance divided by its marginal is (1−exp(−H))R. Maximizing the corresponding squared-weight-sum to variance ratio gives cap(R)/(1−exp(−H)), and capacities add over independent blocks. The constant o_H(1) is uniform in tree size by the F123 small-block argument.

We may compress any chosen component to one activation bit of bias p/b, where b=p+(1−p)Δ. When active generate its actual leaves with common bias b and correlations (R_ij−Δ)/(1−Δ) off diagonal. These are still tree correlations and the random cut construction with independent bits realizes them. Use fresh conditional marks independently for different activated components. The resulting pair probability within one is p[b+(1−b)(R_ij−Δ)/(1−Δ)], exactly p²+p(1−p)R_ij. Across blocks the activation or retained leaf pairs are independent as needed. A singleton can be compressed by the same formula. Each compressed block contributes only p/(b−p) to S. Its empty activation guarantees all its leaves miss.

For any fixed A₀>0, consider rounded phases with Y=p C′/Z≤A₀. We show that, for arbitrary small η,δ>0, all sufficiently large T,Z admit an adverse law there with

    Z P(no hit) ≥ (1−δ)/(L_H Y+η).                                  (1)

Argue by subsequences. Pass to a limit of Y and of the total component count times p/Z, bounded by A₀/l₀. If that count ratio tends to zero, compress all components. The exchangeable pairwise independent activation law of F123 gives Z times all-miss probability tending to infinity.

Otherwise, compress all components larger than N leaves. Their number is at most C′/(N l₀). The remaining types are finite on the fixed mesh. Pass to converging ratios n_j p/Z and compress those with zero limit. Also compress a small fixed fraction f of copies of each remaining type to ensure a positive limiting ratio for the pooled activation type if necessary. Take subsequences for the compressed counts as well. Rounding to integer counts is negligible. All nonempty types in this new problem satisfy the replicated lemma, including the new singleton type whose bias ratio tends to 1/Δ. By choosing N large and f small enough at fixed H,Δ,A₀, the extra contribution to S/Z from compression is bounded in the limit by

    A₀ (1/N+f)/(Δ l₀) < η/2.

Uncompressed contribution is at most L_H Y/(1−p). Use the replicated lemma with ε<δ. This proves (1) along the subsequence and hence uniformly by contradiction.

## Conclude the transfer

Choose these joint laws separately in each phase (there are only finitely many rounded outcomes for each finite tree). For the high-cost phases use any matching law. Jensen and the expected work estimate give

    E[1{Y≤A₀}/(L_H Y+η)]
       ≥ 1/[L_H(1+(exp(H)−1)Δ)+η] − 1/(L_H A₀+η).

Multiply by (1−δ)(1−r), with 1−r tending to 1−exp(−H). After the joint lower limit send A₀ to infinity, δ and η to zero, Δ to zero at fixed H, then H to infinity. The factor 1−exp(−H) cancels the one in L_H. This proves the sharp lower bound. All auxiliary choices were fixed before the corresponding joint limit, so no relative growth restriction on T and Z is imposed.

## Evidence and limits

Python 3.13.12, python3.13 -B verify.py. The finite construction used 10^9 two-leaf blocks with correlation 1/2 and 10^9 compressed activation bits, p=1/1000 and Δ=1/4. A rational diagonal factorization and sparse signed atoms substitute for a matrix square root, with centered integer corrections on one coordinate at a time. Exact enumeration of 1297 weighted entries matched all category means and projected covariances, including cross-type moments. Empty mass was 26973/145454572700, exactly 99% of the aggregate second-moment upper bound. The script also checks unbiasedness and numerical cost control on 1025 grid points at three mesh widths. This is a small-dimensional realization. The transfer proof does not promise efficient enumeration or small finite thresholds. Charged 49615 under 180000. Inference costs unknown. Manifest c1b25b4c4aec0b8f0e09cb57eb5c9a7f36903ead650ce3dcc37f32c7baf89429. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Yang, Alajaji and Takahara](https://www.tandfonline.com/doi/abs/10.1080/03610918.2018.1468459) develop union probability bounds using pairwise information. The linear second-moment method is related to the [Gallot–Kounias bound](https://scispace.com/pdf/bounds-for-the-probability-of-a-union-with-applications-449ex2f0b8.pdf). The result here proves asymptotic sharpness after optimizing this ultrametric family under a work budget. It does not extend by assertion to arbitrary specified pair matrices, observed internal nodes or higher moments. What happens if triples or all fixed-order joint laws are also checked?
