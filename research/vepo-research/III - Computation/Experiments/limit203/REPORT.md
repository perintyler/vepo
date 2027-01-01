# Exact limiting synchronization frontier

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same model as parallel202. B≥1 fixed. N→∞, R/ln(N/B)→a∈(0,∞). The minimax expected cost ratio, even with disclosed histograms, converges to

    max{ C_B, a(exp(1/a)−1) },

where C_B is the blind199 price of sequential discovery including unsupported rows. For B=1, C_B≈1.41024549 and the crossing is a≈1.53326070. Only the larger penalty survives. In particular a logarithmic depth can attain the sequential limit. The random logarithmic phase resembles [Chrobak et al.'s online bidding](https://www.cs.ucr.edu/~neal/Chrobak08Online.pdf). Here rounds pay for increments of exposure among surviving rows, multiple thresholds are hidden simultaneously, and search stops separately for each covered class. The lower handles adaptive round lengths.

## Upper

Let T=ln N and p* the blind199 marking cutoff. Draw iid continuous uniform priorities. As in parallel202 expose intervals of priority, skipping classes already served. Reserve ceil(√T)+2 rounds, leaving J. Between l=1/(NT) and p* place J cutoffs l exp((j+U)d) with j=0..J−1, U uniform on [0,1], d=ln(p*/l)/J→1/a. Include p*, and refine by the uniform additive mesh with ceil(√T) pieces on [0,p*]. Complete natively beyond p*.

A size-s class pays in probe units the expected left rectangle sum for s(1−p)^(s−1) from zero to p*, conditional on the phase. Refining can only reduce cost. The first unrefined rectangle is O(1/T) uniformly since s≤N. Every other unrefined rectangle starting at p costs at most (exp(d)−1)p s(1−p)^(s−1). Integrating over the common phase concatenates the log intervals, giving total at most

    O(1/T) + (exp(d)−1)/d ∫ₗ^{p*} s(1−p)^(s−1) dp.

For s→∞ the native miss ratio s(1−p*)^s/B tends to zero. For each bounded size, the additive mesh makes the sum converge to its integral, the sequential hitting probability. Unsupported rows pay exactly 1+Bp* in expectation. A subsequence of worst sizes is constant or tends to infinity, so this proves the uniform upper bound. The lower C_B follows from blind199 by rounding nuisance and heavy counts to fit each N, since sequential probes may simulate synchronous rounds.

## Lower for large hidden classes

Put H=exp(√T), K=ceil(T²⁰). Independently sample K log-uniform values x on [H,N/H], set class sizes s=ceil x and fill the remaining rows with one more class. These fit for all sufficiently large N, with OPT=(K+1)B. Randomly relabel the rows. Ignore the filler in the cost lower bound. Give the algorithm even the histogram.

Postpone uninformative native decisions. Given any transcript, a batch of q distinct still uncovered labels samples uniformly without replacement from the surviving positions. Thus generate the entire sequence from iid uniform priorities on abstract rows. Scan forward to take q surviving labels, skipping only classes hit in earlier rounds. Expose identities and all their class memberships only after the batch. This is valid by deferred uniform assignment of actual labels to abstract positions and of the remaining newly covered labels to their class mates. Removing whole classes preserves uniform order among survivors. In particular, a batch corresponds to an interval (p,u] in priority, at adaptive endpoints. For each class untouched at p charge every priority in that interval. Duplicate probes pay. Clipping to a smaller interval can only decrease this count, since the untouched test becomes stronger.

Work on [H²/N,1/H²] of log length T−4√T. For fixed endpoints the mean charge per random class is

    (u/p−1) E[s p (1−p)^(s−1)] ≥ (u/p−1)(1−o(1))/T

uniformly. Indeed s≥x, s−1≤x, so multiply by T−2√T and integrate p(1−p)^x dx over [H,N/H]. This equals p/|ln(1−p)| times the difference of endpoint powers, tending uniformly to one. For u/p≤T² the raw second moment is O(T⁴). Conditional on size s the first two factorial moments are s(u−p)(1−p)^(s−1) and s(s−1)(u−p)²(1−p)^(s−2). Bound powers by exponentials and use boundedness of z and z² times exp(−z) for z=sp.

Take a deterministic grid with log spacing ≤T^−2 and O(T³) points. Chebyshev over K independent classes and the union bound give simultaneous error ≤T^−2 in empirical mean for all grid pairs of ratio ≤T² with probability 1−o(1), since O(T¹⁴/K) vanishes. Round arbitrary intervals inward. With z=u/p, the resulting ratio minus one is at least exp(−2/T²)z−1, permitting empty intervals with zero charge. Thus the normalized lower bound is (1−o(1))(z−1)/T−O(T^−2) uniformly. An interval of ratio above T² already forces a diverging bound by restricting to its first factor T².

If probing stops short of the right endpoint, native completion alone forces a diverging ratio with high probability. With probability tending to one at least one class in [H,2H+1] has no priority through 1/H², by independence and per-class probability Ω(1/T). Its native cost H or more dwarfs KB. Otherwise the clipped intervals cover the whole log range. Pad to R with empty intervals. On the simultaneous event Jensen gives

    sum_j (z_j−1) ≥ R(exp((T−4√T)/R)−1).

Divide by T and account for K/(K+1) and vanishing accumulated errors. This proves the lower even with adaptive feedback. The uniform event removes any dependence on how endpoints are chosen. Average over the hidden distribution to extract a fixed instance. Sol separately obtained a discrete grid construction and queried the upper transition, resolved here by monotone refinement plus subsequences.

## Finite check

Replay nice -n 15 python3.13 -B test.py all. Python 3.13.12, 749952 policy cells and 135168 integral terms. Log-domain arithmetic and 64 midpoint phases, nine sampled sizes for each schedule. These are numerical checks at enormous modeled N. At T=160 and a=1 the giant class gives 1.85713 vs limit 1.71828. At a=3 size three gives 1.43287 vs limit 1.41025. Convergence can be slow. The lower log-integral estimates stayed within .01 of one. No timing or actual N-row allocation. Lean candidates include the finite interval moment identities, phase integral identity and Jensen product step. Next derive the finite-depth price of removing the extra synchronizations near the cutoff.
Evidence manifest SHA-256 ed7dbf840a63376cec437454535b476633327f7ddd1cd6d0f84b3dd53a952698.
