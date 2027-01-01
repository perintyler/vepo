# Exact leading cost of a fixed number of feedback rounds

Saved 0000cc309fc0b4066a59bdc600cb4dbef0c5507a765eb16ff2ee6dee57d84bae, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence dd58d206833c46985106bdec5a50942a918319fcc5c7bef35ad7078f583d8ca6. F412 unit Gaussian score noise, μ=h/2, fixed R≥1. Randomized policies must identify every candidate with probability at least p for fixed 0<p<1, with a hard cap T on total samples. Then

    T_opt ∼ 2p N ln^(R)(N) / μ²

where ln^(R) denotes R iterations. [Agarwal et al., limited rounds of adaptivity](https://proceedings.mlr.press/v65/agarwal17c/agarwal17c.pdf) obtain iterated-log rates for coin identification. See also [adaptive sensing](https://arxiv.org/pdf/1111.4646). Here the likelihood bound allows every mean vector with squared Euclidean norm at most μ², including mixed diagnostic tests. The leading constant uses the known single exceptional case and the ability to randomize under a hard cap. No claim of historical priority.

## Lower bound

Let ℓ_R=ln N and ℓ_j=ln ℓ_(j+1). Assume Tμ²=O(Nℓ_1), since otherwise the bound is automatic along any diverging-ratio subsequence. Fix 0<γ<1. Batch energy for coordinate i is the sum of squared means assigned to i in that batch. Total energy across all coordinates and batches is ≤Tμ² by the tent bound. Declare a crossing if the true coordinate receives more than 2(1−γ)ℓ_j energy at batch j. Average over a uniform hidden index. First crossing in batch one has probability at most Tμ²/(2N(1−γ)ℓ_1).

Against the auxiliary zero-mean model the true log likelihood ratio through each batch is half the accumulated energy V plus a centered Gaussian-increment martingale M of predictable variance V. This remains true for adaptively chosen rows. Conditional Gaussian integration gives E exp(λM−λ²V/2)=1. On paths without crossings through j, V≤(2(1−γ)+o(1))ℓ_j. Thus log likelihood exceeds (1−γ/2)ℓ_j there with probability o(1), by exponential Markov with a small fixed positive λ.

For each j>1 the next batch design is known at the preceding feedback point. On paths satisfying the preceding likelihood cap, the probability of crossing at j is at most

    exp((1−γ/2)ℓ_(j−1)) Tμ² / (2N(1−γ)ℓ_j)
    = O(ℓ_1 / ℓ_j^(γ/2)) = o(1).

Indeed change measure on the past only and use the energy bound under the auxiliary law. Correct decoding on paths satisfying the final cap has average probability ≤N^(−γ/2) since null guess probabilities sum to one. Therefore the first crossing probability bound must be at least p−o(1). Let γ decrease to zero. Sol batch413 independently confirmed the argument.

## Matching construction

The score max(2t_i(1−x),2(1−t_i)x) at reference posterior x is legal by choosing prior 1−t_i and classification rewards. Its mean gap is μ precisely on case i and zero elsewhere. Include a uniformly random subset of ceil((p+γ)N) candidates with 0<γ<1−p. At batch j obtain ceil(2(1+γ)ℓ_j/μ²) observations per survivor. Keep those whose sample sum divided by the square root of sample count exceeds √(2(1+γ/2)ℓ_j). Stop unsuccessfully on exceeding ceil(N/ℓ_(j+1)) retained cases before the last batch. At the last batch require a single survivor.

Conditional on true inclusion its miss probability vanishes in each fixed batch, by the diverging threshold margin. The expected false passes are ≤N exp(−(1+γ/2)ℓ_j), negligible relative to the next cap, and vanishing absolutely at the end. Markov and a finite union bound suffice. Success exceeds p eventually. All later batches together cost O_R(N/μ²), leaving leading coefficient 2(p+γ)(1+γ). Let γ decrease to zero. The fixed-R proof does not allow substituting a growing R without further bounds.

## Evidence

Python3.13.12 -B corrected.py reproduces second.txt. Illustrative conservative finite schedules include four fifths of candidates, with risk split across stages. At N=2^1024 and R=1,2,3 their energies per candidate are 1288,43.9021,42.8506. These are upper schedules with floating tail estimates, not optimum measurements. Initial overflow preserved, see AMENDMENT.md. Exact target hinge checks. 3360 units including replay and 2000 reserved for original. Inference unknown. Next ask how the model changes if diagnostic outcomes can be reused across score calculations.
