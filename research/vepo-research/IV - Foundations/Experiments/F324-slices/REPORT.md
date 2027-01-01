# Sharp deficit rate for interchangeable checks

Saved 6622dba79ada3ea114a638927d28c740fd18ee231bb1d6c858f5db50e1e3a0ad, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence f5ee9c1cb0d886f5b16b80e8131c4ec27fc2d0439cc7d9343b5977d304a87aea.

In F323's setting suppose the ambiguity predicate on a given b-check batch is invariant under permutations of m of the b checks. The underlying workload need have no such symmetry. When histories give marginal tables through b−s, the largest possible difference in ambiguity probabilities is O(min(1,√(s/m))). In particular the lower construction in F323 attains the order for m=b and even b, also for decision regret when every possible batch has this symmetry. This refines the rate in that class. Compare [Paturi on symmetric approximation](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/Paturi_1992_stoc.pdf), which treats degree up to constants at fixed error. The issue here is the error at a degree just short of complete observation.

## Reduction to a univariate polynomial

Write the b-bit density difference as full parity times a polynomial h of degree ≤s−1 as in F323. Freeze values outside the interchangeable block without renormalizing. Ambiguity is an interval of the active count on the block by symmetry and monotonicity of the two extremal decisions. On layers j of the block let a_j be the sum of the restricted h at that layer divided by 2^m. Then B(z)=Σ a_j z^j is divisible by (1+z)^(m−d) for d=s−1≤m. Indeed each monomial on j' distinct bits contributes a multiple of z^j'(1+z)^(m−j'). The case s>m is trivial. The desired signed sum is an alternating interval sum of the a_j up to an overall sign. The sum of their absolute values is bounded by the conditional uniform mean of |h|. Averaging these bounds costs at most two.

## Arc proof

Normalize Σ |a_j|=1. Set r=√((d+1)/m), N=m−d, Q=B/(1+z)^N. It suffices to consider arbitrarily small r, so N−1≥m/4. On |t|≤r,

    |2^N Q(exp(it))| ≤ cos(t/2)^(−N) ≤ exp(C(d+1)).

Interpolate Q on d+1 equally spaced angles in this arc. In each Lagrange basis term evaluated at exp(it) for |t|≤π, numerator factors have modulus at most |t|+r, while the product of denominators for node j is at least (c r/d)^d j!(d−j)! by chord spacing. Sum over j and use d!≥(d/e)^d to bound 2^N |Q| by exp(C'(d+1))(1+|t|/r)^d. For d=0 the constant bound suffices.

Fourier inversion against the alternating interval kernel costs at most 1/|cos(t/2)| by the geometric sum. On |t|≤Ar for a fixed large A, use |B|≤1 and take r small enough that Ar≤π/2. The integral costs O(r). Elsewhere the integrand is bounded by

    exp(C'(d+1))(1+|t|/r)^d exp(−m t²/32),

since the kernel consumes at most one power of the cosine and cos(t/2)≤exp(−t²/8). Take A large enough to absorb both growing factors into exp(m t²/64) by comparing constants and log(1+|t|/r) with (t/r)². The tail integrates to O(1/√m). Endpoints follow by continuity. Sol arc324 supplied the interpolation and endpoint argument.

## Finite extremizers

For m=b, a signed difference on weight levels must annihilate polynomials through degree m−s. Conversely any such difference of variation at most two is achievable by uniform conditional layers and adding common mass as needed. Maximizing any nonzero interval sum takes place on the boundary of this norm ball. In a fixed orthant there is an extremizer with at most m−s+2 nonzero entries by the equality count. Fewer cannot work by Vandermonde independence. On a support X of that size, barycentric weights proportional to the reciprocals of the products of pairwise differences at each point span the nullspace. Every inclusive interval can be realized as ambiguity with one extra unknown bit by selecting nested count thresholds.

Run python3.13 -B offline.py. First.txt records min and max over s of (m+1) times squared worst diameter divided by s. Exhaustive supports through m=13, all ratios between 1 and 3. First run 218518 units, reserve a replay under 1500000. Inference unknown. The block proof does not address highly asymmetric rules with small interchangeable sets.
