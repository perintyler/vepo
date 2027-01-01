# Fewer inspections by retaining typical local eigenvalues

Saved aadb80eeffb72cdc66c514d5c9d07d6bea2d91351a06f77c46efb64548e7c79c, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6b2b89d31896c134f35669736bcfb7ad4df82b7cb096bd546af157b1bd29bb6a.

F524 layout [8]^d with four-symbol source boxes. With 9^d iid tasks, O(3^{−d}) expected absolute error is achievable at per-task probe cap

    (1.184815)^d · O(1),

improving on F519's (4/3)^d exponential base. This changes the quadratic statistic. It allows a constant factor more bias. It does not contradict the tape lower bound for the previous statistic.

## Construction

For an axis define two functions of equality of trial indices, represented by distance polynomials p(z)=(1+7z)/4 and q(z)=(−3+7z)/4. A constant coefficient c means value 8c at equality, and linear coefficient b means 8b/7 on inequality. For a string σ of p and q take the product of these functions across axes. Form an unnormalized pair kernel by weighting each product by u_σ, with 0≤u≤1. Let k count the p coordinates. Put

    L=∑ u_σ 2^k=3^d E u,   E under iid p-symbol probability 2/3.

Choose u to retain k≥m, where m is the largest threshold retaining at least half the probability. Thus L≥3^d/2. Sample s trial indices iid uniformly, paying once per distinct trial, and average the kernel divided by L on all pairs of positions.

To see the normalization, divide the unnormalized grid matrix by 8^d. On a four-symbol box the two one-axis matrices are the constant projection and minus the orthogonal complementary projection. They have disjoint ranges. Thus all local spectral norms are at most one. Globally the two one-axis matrices have constant eigenvalues 2 and 1, and centered eigenvalues 0 and −1. The row sum is L. Every eigenvalue has magnitude ≤L by the coordinatewise absolute comparison for nonnegative u. Hence the normalized score has population bias ≤1/L by F516's covariance bound and full-tape magnitude ≤1.

## Energy and rate

Under independent uniform indices the two local functions have Gram matrix

    G = [[4,2],[2,8]].

Indeed their values at equality are 2 and −6 and at inequality both are 2. Thus the scaled second moment of a single pair is V=uᵀG^{⊗d}u/L², independent of the sign tape. As in F519, conditional variance of the all-pairs average is at most 4/s+2V/(s(s−1)), using the global spectral norm for the one-shared-position term. Take s=ceil(√V)+1, then average across tasks.

Among all such nonnegative u with E u≥1/2 the minimum numerator has exponential base

    B=min_{z>0} (4z²+4z+8)/z^{4/3},    z*=(1+√65)/4.

In particular √B/3≈1.184814039. For our threshold m=2d/3+o(d) by concentration, summing with z* to the total number of p symbols in both strings bounds energy above by (4z*²+4z*+8)^d z*^{−2m}. For the converse symmetrize u by convexity using positive definiteness of G. Some type k=2d/3+o(d) has value at least 1/3 since a window of width d^{2/3} has probability tending to one. Keep only that type paired with itself, using nonnegativity. Its weight is the coefficient of s^k t^k in (4st+2s+2t+8)^d. Tilt both variables to z*. Both type margins now have mean 2d/3. Rounding the four positive tilted cell frequencies to integer counts with both margins k changes them by o(d). The corresponding multinomial probability is exp(−o(d)) by Stirling, giving the matching base. See [Csiszár on joint types](https://iest2.ie.cuhk.edu.hk/~whyeung/post/manuscript/06_SAEP/method%20of%20types.pdf). Sol independently verified the proof. No priority claim.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt, 559601 presummed units per pass, 1119202 with replay. Two exact energy calculations agree through d=64. Columns d, cutoff, retained probability, ceiling root second moment, analogous untrimmed ceiling, and finite root rate. At d=32 the ceilings are 123 versus 9955. At d=64 they are 14108 versus 99101253. Add one for the cap used here. These computations are algebraic, with no grid materialization or performance measurement. The lower argument is specific to nonnegative u and this uniform-draw second moment. Inference unknown. Next test signed choices of local eigenvalues.
