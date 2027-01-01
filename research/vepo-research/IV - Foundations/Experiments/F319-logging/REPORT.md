# A single erased check need not increase statistical cost

Saved 844511ba1d54bac9ff7a8d0b429b670d27a3e901d0be2c5b864731f31c9a98cb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 110c1527c15aea333b06ae14499b7d154766abfdf547a7dd66eae1a05f7e1afc.

Given n≥2 checks, iid histories from an arbitrary law on binary outcomes and a known monotone rule f, choose one input to leave unchecked in advance. Risk r_i is the probability that either decision remains possible, i.e. that i is pivotal. Require excess risk ≤ε with confidence .9. In each historical run the omitted index J is uniform independent of the outcomes and of other runs. For small ε the minimax numbers of histories are

* Θ(log n/ε²) with all n outcomes.
* Θ(log n/ε²) with J and the other n−1 outcomes.
* Θ(n log n/ε²) with J and just whether the decision was ambiguous for f.

No independence between bits is needed. These are information bounds. The middle estimator below can require exponential preprocessing. Compare [population recovery via precomputed linear estimators](https://arxiv.org/abs/1702.05574). That setting permits independent per-bit erasures or noise and targets a full distribution. Here exactly one bit is missing, the full law is unidentifiable, and the target is each monotone decision's pivotal probability.

## A bounded second moment from a flow

Fix target i, put m=n−1. For a monotone Boolean function g on the other m inputs, seek an unbiased estimate of g(x) conditional on each complete row, averaging only over the erasure. This suffices because the pivotal indicator equals f with i set to one minus f with i set to zero. Write σ(x)=(−1)^|x|.

Use the m-cube with an extra reservoir vertex. Seek an antisymmetric flow with net outflow n σ(x) g(x) per cube vertex x, opposite total supply at the reservoir, absolute capacity 6 per cube edge and 6 ceil(√n) per reservoir edge. If J≠i, the observation identifies the undirected edge (x,y) differing in J. Return σ(x) times the flow x→y. Both endpoints give the same result. Ignore the observed i bit. If J=i, x is known and we return σ(x) times the flow from x to the reservoir. The mean is exactly g(x). Conditional second moment is at most 36(m+ceil(√n)²)/n≤180. The difference of two such estimators has second moment ≤720. Use O(1/ε²) samples per mean and O(log n) independent groups. Chebyshev and the binomial majority tail for the median give simultaneous errors ≤ε/2 with confidence .9. Choose the smallest estimate.

To see the flow exists let A be any subset of cube vertices, b its edge boundary size, h(x)=2|x|−m. Multiplying the signed sum Σ_A σg by m and pairing terms at both ends of each internal edge bounds its absolute value by b plus the number of internal edges on which g changes. Orient edges toward larger sets. The latter count is a sum of nonnegative g(high)−g(low), at most Σ_A |h|+b by summing the contributions at each vertex including boundary edges.

Set ψ=clip(h/√m,−1,1). Pointwise |h|≤hψ+√m. The sum Σ_A hψ is at most √m |A|+b since each internal edge contributes at most 2/√m, there are ≤m|A|/2, and each boundary term is bounded by one. Thus n |Σ_A σg| ≤3b+(2√m+1)|A|, within capacity. Complement cuts containing the reservoir. Max-flow min-cut with a source and sink for supply and demand proves feasibility. Sol residual319 audited the bound including the added unit when passing from m to n. This argument exploits monotonicity. The parity of all m target bits alone would require large weight on J=i.

## Sharpness and logging policy

With complete rows estimate all pivotal indicators directly. With identity and flag alone use n times the flag if J=i, zero otherwise, with second moment ≤n. Apply the same median argument.

For lower bounds let t=floor(n/2), a=t/n and f the threshold at t+1. Under the uniform law on layer t, omitting i is ambiguous iff bit i is zero. For a hidden index i tilt this law by density 1+16ε(X_i−a), using ε≤1/64. Relative to baseline its risk drops by s=16ε a(1−a)>2ε, all others increase by s/(n−1). Full-row χ² divergence is (16ε)²a(1−a). For identity plus flag the divergence is exactly 1/(n−1) times as large by averaging the Bernoulli divergences. Full support if desired follows by mixing in a common quarter of uniform noise. Symmetry keeps the gap above ε and mixing cannot increase divergence. Against a uniform hidden index independent of reference data, recovery probability is 1/n. Applying F304 binary data processing to recovery yields both lower bounds. Erased rows are obtainable by randomizing full rows.

Sol trace319 contributed a second obstruction. Near a fair product law, perturb by parity on all except i. Only mask i can detect the change, yet the central threshold's pivotal probability changes by the amplitude times a central-layer probability of order 1/√n. This reconciles one informative mask with the full-data rate.

In the stronger F317 population experiment, logging all the uniform one-omission curves by omitted identity also identifies every proper moment. For any proper A choose j outside A and use AND on A∪{j} when omitting j. Its ambiguity equals the moment for A. The full count histogram gives the top moment. The flag sample complexity above concerns only one given f.

## Checks

Python3.13 -B offline.py and lower.py reproduce first.txt and second.txt. All monotone tables on one through four inputs passed exact flow construction, edge consistency, unbiasedness and second-moment checks. Every cut through dimension three was also checked directly. Exact divergence ratios through n=10. First pass 146814 units, reserve one replay under 1400000. Inference unknown. Next ask how many erased bits break the constant statistical price.
