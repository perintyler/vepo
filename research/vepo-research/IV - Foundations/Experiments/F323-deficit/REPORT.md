# Missing just one more outcome creates a population error floor

Saved 6622dba79ada3ea114a638927d28c740fd18ee231bb1d6c858f5db50e1e3a0ad, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ff177ca454dd37d6778356c8099c6c240d07ec6018595593ed7ab1ff889a6461.

Given every marginal table through size b−s with 1≤s≤b, and n>b, consider the probability that b specified checks leave a known monotone rule ambiguous. Across laws consistent with the tables this probability has worst-case diameter exactly

    2 binom(b,floor(b/2))/2^b      when s=1,

and at most O(min(1,s/√b)) generally. These bounds also upper-bound minimax excess risk for choosing the best b checks. Optimize under any single compatible law for twice the diameter, or minimize each batch's worst compatible risk for a single diameter. Even observing population marginals cannot reduce decision regret below Ω(√(s/b)) for some instances with even b. Workloads can be arbitrarily dependent. No runtime claim.

## Upper bound

On b bits the ambiguity event A is the difference of two nested monotone predicates. On a chain activating one bit at a time it is an interval. With U uniform on the cube and χ the full parity sign, |E_U χ A| is at most the central binomial mass. Indeed average over random maximal chains with binomial layer weights. On each chain the alternating sum on any interval is at most the central coefficient by Pascal telescoping. A single middle layer attains this bound, using a threshold with one relevant unobserved bit. The same bound holds after any restriction with the remaining dimension.

Write the density difference on the b-bit projection relative to U as χh. Equality of marginals means Fourier coefficients through degree b−s vanish, so h has degree at most s−1, and E_U |h|≤2. For s=1 it is constant and opposite parity laws attain the diameter. Extra coordinates may be independent and irrelevant.

For t∈[−1,1] apply the Boolean noise operator T_t, multiplying each Fourier level j by t^j. For t≥0, independently keep each bit with probability t and resample it fairly otherwise. For t<0 start from the complemented vector using |t|. The number R resampled has law Bin(b,1−|t|). Conditional on the resampled set, the alternating interval bound gives

    ||T_t(χA)||∞ ≤ C E[1/√(R+1)] ≤ C'/√(b(1−|t|))

by Jensen applied to the reciprocal moment, E[1/(R+1)]≤1/((b+1)(1−|t|)). Thus P(t)=E_U h·T_t(χA) has degree ≤s−1 by orthogonality, with |sin θ P(cos θ)|≤C''/√b for all θ. The trigonometric Bernstein derivative bound at zero gives |P(1)|≤C''s/√b. This is a noise interpolation argument related to [polynomial inequalities on the Hamming cube](https://arxiv.org/abs/1902.02406).

## A family with different best batches

Sol deficit323 suggested squaring the low-degree Krawtchouk reproducing kernel to boost central mass. The following extension keeps a common reference for all possible omissions. Compare the [discrete moment approach to limited independence](https://arxiv.org/abs/1201.3261). Here the laws share arbitrary low marginals and exact identification of a decision is at issue.

Take b=2t, n=b+1, complete uniform measure, K_j(x) the sum of all parity signs of j-subsets, and K_j(t) its value at weight t. Let R be the sum over even j≤floor((s−1)/2) of K_j(t)K_j(x)/binom(n,j). Set q=R²/E R². Its degree is at most s−1 and q(t)=q(t+1)=R(t) by orthogonality and even symmetry. From (1−z)^t(1+z)^(t+1) we have K_(2r)(t)=(−1)^r binom(t,r). Thus

    R(t)=Σ binom(t,r)²/binom(2t+1,2r)=Θ(√s),

where 0≤4r≤s−1. Indeed each summand equals the product of central coefficients of orders 2r and 2(t−r) divided by that of order 2t, times (2t+1−2r)/(2t+1), hence order 1/√(r+1).

Hide index i using the nonnegative density q(x)(1−(−1)^t χ_[n]∖{i}(x)), where the character is parity on all bits except i. The perturbation has Fourier support of degrees ≥b−s+1, so it preserves normalization and all observed marginals of the reference q. Use threshold t+1. Ambiguity when omitting j requires exactly t active among the other b bits. For i this has probability zero. For j≠i the perturbation cancels on that event by averaging over bit j since q(t)=q(t+1). Thus every other choice costs q(t) binom(b,t)/2^b=Θ(√(s/b)). Some hidden index receives at most 1/n selection probability. Mixing each law with the same uniform component ensures full support at constant loss. For more redundant inputs use irrelevant bits and replace them in a proposed batch by available relevant observations. The gap for growing s remains open.

## Verification

Python3.13 -B offline.py reproduces first.txt. Checked alternating interval maxima through b=80, exact reproducing identities at all deficits on even b through 40, and joint moment matching and every candidate risk directly through b=8. First pass 356380 units, reserve one replay within 1500000. Inference unknown. Next test whether the larger deficit admits a stronger upper bound.
