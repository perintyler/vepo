# Spectral resolution and its composition law

Saved 761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b942c566b3a3943150b04ad9a906e6dfa4db18c61e8f1a54163ff3dd7cd05120.

## Formula

Fix a nonempty trial list. As in F516, each conditionally independent source is read by a set R of trials, including private sources. Arbitrary local sign responses on an iid task have common conditional mean x given latent state. Observe the entire sign vector Y per task. Define

    Λ = sup ||A|| over real symmetric A with ||A[R]||≤1 on every reader set.

Norm is spectral and brackets denote principal compression. Then the F516 covariance width T=2/(1+Λ). The minimax expected absolute error for μ=E x² from N≥1 independent tasks is within universal constants of

    1/(1+Λ) + 1/√N.

If a pair is uncovered, Λ is infinite, T=0 and its product estimates μ directly. Otherwise the feasible matrices are compact by entry bounds. In the F516 dual use D=diag(d) and write 2H−D=D^{1/2} A D^{1/2}. This works on positive support with zero extension since the local inequalities −D[R]⪯(2H−D)[R]⪯D[R] and pair coverage force the zero rows. Thus A is admissible. The sum of H entries is one, bounded above by (1+Λ)∑d_i/2. Equality is attained using a maximizing A, negating if necessary and conjugating by diagonal signs to get a nonnegative unit eigenvector u of eigenvalue Λ. Set d_i=2u_i²/(1+Λ). Sol independently verified both directions.

Every such optimal score YᵀHY lies between (1−Λ)/(1+Λ) and 1 by applying the global norm bound to D^{1/2}Y. Its expectation lies between μ and μ+T by F516. Average and subtract T/2 for absolute risk ≤1/√N+T/2. The F516 indistinguishability construction forces risk ≥arcsin(T)/π. Even observing the latent state cannot beat order 1/√N uniformly, by taking x in {0,1} with mixing probabilities 1/2±1/(8√N). Their N-sample KL is bounded below the threshold for vanishing testing error by the Bernoulli formula and Pinsker. No conditioning penalty is needed for the signed estimator.

## Composition theorem

Make trials ordered pairs and sources read on all Cartesian products R×S of reader sets. Then Λ of this architecture is exactly the product of the two Λ values. For the lower bound take tensor products of extremal matrices. Uncovered pairs lift directly. For the converse first note a block version of the norm bound. If trials carry arbitrary vector spaces, compress each space to the direction of the corresponding component of any test vector, choosing an arbitrary unit vector for zero components. Local norm bounds persist and the quadratic form on that vector is preserved. Thus the same scalar Λ bounds the global operator norm. Fix S and group by first coordinate. The block bound on all R yields norm ≤Λ₁ on the whole first coordinate times S. Now group by second coordinate and apply the same result to get ≤Λ₁Λ₂. This proof concerns product reader sets. It does not imply that generic composition of repositories preserves a product law.

For all k-subsets of n trials, 2≤k≤n, Λ=2n/k−1. The witness is 2J/k−I. For the upper bound take any admissible A with largest eigenvalue ||A|| after sign reversal if needed, B=I+A and a corresponding unit vector u. Put D₀=∑u_i² B_ii and W=uᵀBu. Pair positivity gives W≤nD₀ by Cauchy. Averaging the local bound B[R]⪯2I over k-subsets gives D₀+(k−1)(W−D₀)/(n−1)≤2. Substitution gives W≤2n/k. Compare the local positivity and structured witnesses of [Blekherman et al.](https://arxiv.org/pdf/2012.04031). Here two-sided contractions are used to price statistical identification. No priority claim.

## Evidence

Python3.13.12 -B bounded.py reproduces second.txt. Initial prospective guard stopped at 500000 before finishing the last case. AMEND.md records revised exact sum of 117376 per pass, total 734752 including replay. All sign assignments for uniform systems through n=9 and two-group instances through m=6. The latter give minimum (2−m)/(m+2) and maximum 1, including negative scores. Finite checks illustrate witnesses only. Inference unknown. Next compare signed and nonnegative use of pairs on product architectures.
