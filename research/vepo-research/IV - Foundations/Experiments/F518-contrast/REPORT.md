# Subtracting some agreements can pay exponentially

Saved 761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence bf441dda137df8b9fa893174e28c60f95eed64b8567f121092d7f278d73f7a1a.

Trials are indexed by [n]^d. Every Cartesian product of d subsets of size k is the reader set of a source, in addition to private randomness. Take k≥3 and n≥2k a multiple of k. Conditional on latent task state all sources are independent and local sign responses have common mean x. Target μ=E x². Put r=(k−1)/(n−1), B=r^d, G=B/(k−1), λ=2n/k−1.

For a fixed nonnegative normalized weighted average S of distinct-trial sign products, the minimum worst absolute bias over choices of weights is B. For even k, even arbitrary recalibration of the single population number E S has exact minimax error

    (B+G)/(2(1+G)).

An affine rule already achieves it. In contrast a bounded signed quadratic has worst bias ≤1/(1+λ^d), an exponentially smaller value since rλ>1. This is a comparison of prescribed statistics, not a lower bound on learning from their full task-by-task distributions.

## Upper

Average uniformly over pairs differing in every coordinate. The graph has degree (n−1)^d. Inside a source box, its adjacency has top eigenvalue (k−1)^d and bottom −(k−1)^{d−1}, by tensoring the spectrum of the complete graph, as in [Alon et al.](https://web.math.princeton.edu/~nalon/PDFS/adfs8.pdf). Singleton blocks have zero adjacency. Apply F516's conditional covariance decomposition and sum traces. This gives

    μ−G(1−μ) ≤ E S ≤ μ+B(1−μ).

Using (E S+(G−B)/2)/(1+G) gives the stated calibrated bound by checking endpoints. The signed control follows from F517 using A=(2J/k−I) tensor-powered d times and uniform leading eigenvector. More explicitly the centered score is YᵀAY/[n^d(1+λ^d)], bounded by one in magnitude. Its expectation differs from μ by at most 1/(1+λ^d).

## Converse

Partition each axis independently and uniformly into k-blocks as part of the latent state. In each resulting box the trials copy a fair sign from its own source. Then μ=0 and a pair at distance h agrees in expectation of the product by r^h, its probability of sharing a box. Write P for the weighted average of r^h. Then P≥B, proving the raw converse. Sol independently verified the raw minimax result. Independent fair signs give zero and aligned signs give one with μ=1. Mixing the latter two reproduces P at μ=P, giving calibrated lower bound B/2 even at odd k.

For even k, consider a second zero-mean construction. Select one coordinate uniformly in the latent state. Independently per box, its source supplies a random balanced sign vector of length k on the chosen axis. Return the sign for the local symbol. A pair inside the box has expected product one for matching symbols and −1/(k−1) otherwise. Therefore the new average Q is the weighted mean of r^h(1−hk/(d(k−1))). Each distance contributes at least B+G to P−Q, since h r^{h−d}≥d for h=1,...,d by r≤1/2. Now mix this second state distribution with all-aligned trials at mixture weight z=(P−Q)/(1−Q) on alignment. This reproduces P exactly at μ=z. Using P≥B and P−Q≥B+G yields z≥(B+G)/(1+G), proving the claim.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt, prospectively summed 274656 units per pass, 549312 with replay. Exact checks cover k in 3,4,6,8 and n/k in 2,3 through d=80, plus balanced sign enumeration at four. At n=8,k=4,d=8 the calibrated nonnegative bias is about 4.98 times the signed upper bound, rising above 2072 at d=32. These are formula evaluations, with exponential numbers of implicit trials. The gain can be hidden by finite sampling error. No priority claim. Inference unknown. Next price access to the signed quadratic when buying individual trials is expensive.
