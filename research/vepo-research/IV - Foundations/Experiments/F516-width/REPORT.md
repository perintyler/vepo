# A computable ambiguity interval from the incidence of shared sources

Saved 761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 36bf9c03be373e3ef8838e2948a5c2f8530373a77dffaad10f2d7ecb58012991.

In F515 let Δ be the supremum gap in μ=E x² between populations with identical full sign law. Each task selects a latent state and conditionally independent sources, each known to be available to a specified set R of trials. Private randomness is included. Arbitrary local sign rules give every trial the same conditional mean x. Put J=11ᵀ and let K be the sum of positive semidefinite cones supported on each reader set R, including all singletons. Define

    T = max t such that diag P=1, P−Q=tJ, P,Q∈K.

Then (2/π) arcsin T ≤ Δ ≤ T. In particular covariance alone locates the full-law identifiability width to within a factor π/2. This does not require observing the source values.

## Proof

[Kela et al., Proposition 1 and Section V](https://arxiv.org/pdf/1701.00652) develop covariance decomposition and realization for latent bipartite models. Here apply the decomposition conditionally and compare two latent populations, then preserve the full observational distribution through thresholding. Reveal sources one at a time given the state. Vector Doob increments of the signs vanish outside each revealed source's readers. Thus orthogonality puts the average conditional covariance in K. For the same second moment matrix S and targets a≤b, take P=S−aJ+aI, Q=S−bJ+aI. Private coordinates allow diagonal additions.

Conversely take any feasible t≥0. Use independent centered Gaussian vectors on each source block of P, sum and take signs. This has x=0. In a second population use blocks of Q and a common latent shift L of law N(0,t), independent of the sources. Conditional mean is x=2Φ(L/√(1−t))−1. Before thresholding, the two full Gaussian laws agree. Two independent residual draws sharing L give scalar Gaussians of correlation t, with sign disagreement arccos(t)/π by planar rotation, hence μ=2 arcsin(t)/π. At t=1 use deterministic signs of L. Bounded traces bound each positive block, so the optimum is attained. Sol independently verified these arguments.

## Dual and procedure

The dual is to minimize ∑d_i over symmetric H and vector d with

    ⟨H,J⟩=1,    0 ⪯ H[R] ⪯ diag(d[R]) for each R.

Indeed pairing P−Q with H yields the bound and these are exactly the blockwise Lagrange constraints. The dual has a strict feasible point using H=I/n and large d, so values agree. On complete overlap graphs the primal also admits positive definite blocks at t=0 by duplicating a diagonal allocation, hence a dual optimum. With a disjoint pair use the symmetrized single pair score with d=0. For a trial vector Y, E YᵀH Y lies between μ and μ+(1−μ)∑d_i by conditional covariance. Thus a calibrated estimator follows. Controlling its finite-sample variability is a separate question.

## What determines the width?

Take two groups of m trials. Each has one source for the entire group, and each crossing pair has its own source. All trials overlap pairwise. Then T=2/(m+2) for m≥2. Write t for this value and c=(1−t)/m. For P take tJ on each group plus cJ on each crossing pair. For Q take (t−c) times the matrix with unit diagonal and off-diagonal −1 on each crossing pair. These have the required difference. For the dual take all d_i=1/(m(m+2)), diagonal H entries d_i/2, crossing entries d_i/2 and remaining off-diagonal entries d_i/(2(m−1)). On each group eigenvalues are d_i and d_i/2−d_i/(2(m−1)), on each crossing pair d_i and zero. Normalization is exact.

For even m instead split the 2m trials into four equal types and add a source for every union of two types. Both architectures have integral matching one, fractional matching two and complete overlap graphs. The latter fractional value follows from equal trial weights 1/m and two disjoint reader sets covering all trials. But Δ=1/2 for the four-type design. Use one representative per type and H=J/16 on them with d_i=1/8 there, zero elsewhere, for the upper bound. For equality use identical outputs within types. At x=0 take a uniform random pairing of types as part of the state, each pair copying one independent fair sign. In the other population half the time set x=±1 equiprobably, otherwise at x=0 use a random pairing with opposite signs within pairs. Both produce all positive or all negative each with probability 1/4 and each balanced word with probability 1/12. This gives an unbounded separation at equal values of both matching numbers. No priority claim.

Python3.13.12 -B bounded.py reproduces second.txt, rational certificate checks through m=64 and full four-sign enumeration. The first script hit its prospective guard before m=128, recorded in AMEND.md. Charges 164880 plus 165392 twice, total 495664. Inference unknown. Next ask if signed scores beat nonnegative pair weights and if finite data preserve the covariance advantage.
