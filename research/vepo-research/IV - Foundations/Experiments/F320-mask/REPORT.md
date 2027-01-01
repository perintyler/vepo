# Learning an inspection mask from partial histories

Saved 844511ba1d54bac9ff7a8d0b429b670d27a3e901d0be2c5b864731f31c9a98cb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence aff3bf1e0b9153c8558ca6a5f011f834115960401a69bdbd3ed51d770c21c397.

Let M=binom(n,b), 1≤b<n. Historical runs are arbitrary iid binary rows with only b outcomes revealed on an independent uniform b-set each time, including its identity. The known monotone decision predicate must be resolved by observing b inputs in the next run. For additive regret ε≤1/(16√b) and confidence .9, minimax history cost is

    Θ((M/b) log(M) / ε²).

In particular two missing positions instead of one can change the price by a factor of order n at fine accuracy. This concerns uniform passive logging. Larger tolerances may admit smaller costs. Compare [population recovery](https://arxiv.org/abs/1702.05574) and the F319 single-erasure estimate.

## Upper bound

For a target mask B choose any j outside B in advance. Keep a history when its observed mask is contained in B∪{j}, probability (b+1)/M. This gives exactly one uniform erasure in that universe. The ambiguity indicator on B is the difference between the monotone functions on B setting all other inputs to one and zero. Apply the F319 flow estimates with j as ignored coordinate, including its zero-case handling in the estimator when j is missing. Return zero on discarded histories, multiplying retained estimates by M/(b+1). Conditional expectation is the desired indicator and second moment at most 720 M/(b+1). Median of means over O(log M) independent groups, each of size O(M/(b ε²)), gives all M risk estimates to ε/2 simultaneously. Sharing the same logs across all targets requires no independence between estimates. Minimize estimates. The construction can have exponential cost.

## Lower bound

Set k=n−b. Use all inputs if k is odd, otherwise ignore one fixed input (eligible under the stated rule class). Eligible observed masks consist of b relevant inputs, leaving an odd number ℓ of relevant omissions. There are L=M eligible masks for odd k and L=binom(n−1,b)=Mk/n for even k. In the latter case L≥n−1≥n/k so in both cases L²≥M and L≥2.

With u=floor((b−1)/2), use threshold u+1 on the relevant bits. On an eligible mask ambiguity is exactly the count interval [u+1−ℓ,u]. Its correlation in absolute value with parity under fair independent bits is

    ρ=2^(−b)[binom(b−1,u)+binom(b−1,u−ℓ)] ≥1/(4√b),

with out-of-range terms zero. Pascal's identity telescopes the alternating sum and the endpoints add by odd length. The central coefficient bound follows e.g. by induction using binom(2s,s)/4^s≥1/(2√s) for s≥1, with b=1,2 direct. Sol mask320 checked the odd length, irrelevant masks and hidden-family size.

Uniformly hide an eligible mask S. Tilt the uniform full row by density 1−λ (−1)^(u+count on S), λ=2ε/ρ≤1/2. Its own ambiguity decreases by 2ε. Every other mask has unchanged uniform marginal by averaging at least one missing parity bit. Under uniform inputs an ineligible mask cannot improve on eligible masks since replacing the irrelevant observation with a relevant one only reduces ambiguity. Thus an ε-good choice identifies S. Against an independent uniform hidden mask and fair rows, per-history KL is ≤λ²/M by the conditional χ² bound, since only observing S changes the observation law. The reference probability of recovery is at most 1/L. Binary data processing as in F304 gives Ω(M log L/(b ε²)).

## Checks

Python3.13 -B offline.py reproduces first.txt. For all n up to eight with every b, enumerated every true row and measurement mask with a representative hidden subset, checking exact marginal divergence and gap. Coefficient and eligible count bounds through n=100. First pass 100632 structural units, reserve one replay within 1600000. Inference unknown. Next replace the exponential flow construction with local estimators.
