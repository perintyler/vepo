# Maximum locality under simultaneous audit risk

Two isolated proposals each have the same n=2m≥4 path names. Each has arbitrary stable fault bits, both states fixed before any private draws. Two calls per proposal, unrestricted named batches and no exchange of replies. Shared randomization is allowed. Each diagnosis must be exact up to one fault, have error at most p=m/(2m−1) on each larger set and attain maximum total savings n²/4 summed over its singleton inputs. Require simultaneous error at most p² on **each pair** of larger sets. The objective is the expected number of common names in the two first batches. This counts opportunities to reuse setup. Same names on different Deltas need not have the same outcomes.

**Theorem.** Let v=n²/(n−1), and let a≤√v≤b be the adjacent bracketing values in the nonnegative lattice {4j−n : 0≤j≤m}. For a=b take the continuous limiting value. The exact maximum overlap is

    n/4 + (v+ab)/(4(a+b)).

This is n/4+√n/4+O(1/√n). The construction gives equal expected singleton work and also bounds the probability that either diagnosis fails by 2p−p² for every pair of inputs. Requiring this latter bound instead of the simultaneous bound yields the same optimum. Independent uniform choices give n/4.

## Necessity and construction

F91 forces balanced first batches X,Y with immediate stopping on a single hit. A fixed double forces error when separated, and each pair has separation probability p by averaging. For two independently indexed doubles the average probability of both separations over all ordered choices of the doubles equals p² on every tape. Hence the risk constraints force each joint separation probability to equal p². The alternative union contract gives the reverse inequality and the same equality by averaging.

Let x,y be sign vectors with negatives indicating selection. Pair separation is (1−x_i x_j)/2 and likewise for y. Thus each product x_i x_j and y_i y_j has zero cross covariance. With each separate pair mean −1/(n−1),

    E (x·y)² = n + n(n−1)/(n−1)² = v.

Now x·y=4|X∩Y|−n. For any attainable signed value t, (t−a)(t−b)≥0, proving the bound after averaging. The loss from the square-root bound is at most O(1/√n) by bounded spacing. Choose either a or b with probabilities giving second moment v, and uniformly permute the two fixed masks together at the indicated overlap. Stop each check on one hit and scan its complement otherwise. It remains to verify every larger fault set.

## Why a second moment suffices

The following argument from Sol joint_tail applies to **any** simultaneously permutation-invariant law of balanced masks with this second moment. Write K=|X∩Y|, L=m−K, R=(K−L)/m. Then E R²=1/(2m−1). Given X,K, sample K members of X and L outside it independently and uniformly within each part.

Consider conditional averaging f↦E[f(Y) | X,K] on the uniform slice. It is self-adjoint by symmetry. Let V_j be the polynomials of degree at most j in membership indicators, and U_j the orthogonal difference from V_(j−1). The operator acts as a scalar on each U_j. Indeed the image of a squarefree degree-j monomial on A depends only on |A∩X|. Expansion in the binomial basis C(|A∩X|,h) makes the top coefficient independent of A and all other terms lower degree. Self-adjointness gives the claim, and V_m contains all point indicators.

Use a product of j disjoint differences of membership indicators. It belongs to U_j by swapping a pair missed by any lower degree monomial. Evaluate at a set X containing the first member of each pair only. The first eigenvalue is R. The second is ((2m−1)R²−1)/(2(m−1)) by sampling two positions on each side. It averages to zero. For j≥3 the absolute eigenvalue is bounded by the probability that both leading pairs split,

    Q(R²)=[K²(K−1)² + L²(L−1)² + 2K²L²]/[m²(m−1)²].

This is convex quadratic in R² with Q(1)=1 and Q(0)=1/4+1/(4(m−1)²). The chord bound gives E Q≤9/20 for m≥3. Also |E R|≤1/√(2m−1). The unconditional centered operator therefore has norm at most h=9/20 when m≥3 and h=1/√3 for m=2.

A pair separation indicator lies in constants plus U₂, by complement symmetry. It is independent of **any** event on the other mask. Thus every case with a double meets both risk bounds. For sets of size s≥3 the individual single-hit probabilities are

    s C(m,s−1)/(2 C(2m−1,s−1)) ≤ q=3p/4,

using the decreasing successive ratio on the nonzero range. For two events of respective probabilities u,w≤q≤1/2 the covariance has magnitude at most h√(u(1−u)w(1−w))≤h q(1−q). The joint probability is at most q²+h q(1−q)≤p². The union probability is at most 2q−q²+h q(1−q)≤2p−p². Both inequalities follow by substitution for 1/2≤p≤3/5 and separately p=2/3. Mandatory inputs cause no errors.

## Evidence and boundaries

Compare [Matei and Skinner](https://doi.org/10.1016/j.jspi.2009.02.012) for maximizing sample overlap under sampling constraints, and [Filmus](https://arxiv.org/pdf/1406.0142) for harmonic spaces on a slice. Here individual work optimality and per-input joint error force a particular moment. The analytic extension to all larger sets uses the harmonic argument from the independent reviewer. Lead derived the overlap objective, sharp lattice interpolation, union extension and independent hypergeometric checks.

Python 3.13.12, python3.13 -B verify.py. Exact triple versus triple checks for every overlap of the fault sets and every extreme mixture with the required moment through even n=78. At n=16 expected maximum overlap is 226/45 instead of four under independent uniform draws. Charged 58407 under 180000. Manifest 64a2635539aefc35def9bf46e871b10cf80067abae4690eb7fb467c3a879ad42. No benchmark or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 4f65fc42da56f52d057c12b96bdc0e4122d29f4585b4cd6cc451685af65f02de, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can arbitrarily many auditors simultaneously attain this locality, and what changes when the joint guarantee must hold for every subteam?

