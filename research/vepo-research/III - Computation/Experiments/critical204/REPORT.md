# Second-order price in the critical synchronization window

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same opaque classes and unsupported rows as limit203. Unit prices B=1 for native and probe. T=ln N. Let p=2(1−p)³ in (0,1), C=1+p, F(z)=z(exp(1/z)−1), F(a)=C. Fix real b and take R=floor(aT+b√T).

## Theorem

The minimax ratio, with or without histogram disclosure, is

    C + L(b)/√T + o(1/√T)
    k=−F′(a), w=1/(1+6(1−p)²)
    E=(4/3)(1−(1−p)^(3/2))², D=wE
    y=(b+√(b²+4D/k))/2
    L(b)=D/y=k(y−b).

Thus at b=0 the excess above C has leading coefficient 0.20727538. There are effectively y√T terminal rounds. This sharpens the first-order maximum rule. The mesh argument resembles high-resolution [quantization of measures](https://arxiv.org/pdf/2503.18779) with a density-dependent distribution of points. Here the one-sided loss is the actual duplicate-probe count, and the number of mesh points competes with the discovery of very large classes.

## Terminal geometry

For fixed cutoffs up to u, a size-three class pays 1+2(1−u)³ plus the left rectangle error for f(t)=3(1−t)². On [x,x+h] the error is

    3(1−x)h²−h³ ≥ (∫ₓ^{x+h} √(3(1−t)) dt)²,

by Cauchy, which puts the square at most 3(1−x)h²−1.5h³. Sum and apply Cauchy again. On any subinterval split into J pieces the error is at least its squared integral divided by J. Clipping cannot increase error because splitting reduces left sums. Equalizing the integrals attains this lower bound up to O(J^−2) on [0,u] for u near p, by Taylor and mesh O(1/J). The local inequality and finite sum are Lean candidates.

## Upper

Use J=round(y√T) terminal pieces on [0,u] for u=p+D/J. Unsupported rows cost 1+u. The terminal size-three cost is at most C+D/J+O(J^−2) since E−6(1−p)²D=D. Add the limit203 geometric refinement between l=1/(NT²) and u with G=R−J−2 random-phase log cutoffs. Extra rounds cannot raise the terminal error. For a class of size s the resulting expected probe count is at most

    O(T^−2) + (exp(d)−1)/d,   d=ln(u/l)/G.

This is C+k(y−b)/√T+O(ln T/T). For s≥T^(1/4) native miss cost s(1−u)^s is negligible. Below that size, the terminal mesh alone incurs left rectangle error O(s/J) by telescoping variation. All sizes except three have a strict uniform slack at p since (s−1)(1−p)^s peaks uniquely at three by the adjacent ratio and vanishes at infinity. This proves the upper for every class without access to the histogram.

## One hard distribution against adaptive policies

Give bulk classes informed share λ=D/(D+k y²). Split the remaining informed cost between size-three classes and unsupported labels with respective fractions w and 1−w. Use K=ceil(T²⁰) independent log-uniform bulk classes from limit203 with H=T³⁰ in place of exp(√T), and round terminal counts to integers. The total fits since K/H vanishes. Put leftover rows in one extra giant class. Relative rounding and padding costs are O(1/K). Hide all labels uniformly. A native decision can be deferred. Even with the histogram given, the extended batch sequence couples to scanning iid priorities exactly as in limit203, retaining all duplicates within each round and skipping all previously served or tried labels. Previously tried unsupported rows have no further probe value.

Write U=H^−2. On [H²/N,U] the clipped bulk intervals of endpoints x,z contribute at least

    (1−O(T^−2))(z/x−1)/T − O(T^−2)

per bulk class simultaneously when z/x≤T². Indeed the limit203 integral factor is at least (1−O(1/H))/T, by x≤U, xH≤1/H and xN/H≥H. Its second-moment estimate O(T⁴), mesh log spacing T^−2, error T^−2 and O(T⁶) pairs give failure probability O(T¹⁴/K)=o(T^−1/2). Inward rounding gives the display. A larger ratio already forces diverging cost. If the policy stops before U, add a clipped final interval for bulk only, paid for by remaining native work at unit price.

For the terminal population, uniformly approximate each interval count by its expectation per type to O(T^−2), as well as the unhit triples and probed unsupported fractions at each stopping endpoint. Each variable per class is bounded by three. Chebyshev on an additive T^−3 grid with O(T⁶) pairs costs O(T¹⁰/K) failure probability. Bracket by inward and outward endpoints, using monotonicity under interval inclusion and bounded derivatives of the polynomial expectations. Empty inward intervals have expectation O(T^−3). Summed over O(T) intervals all additive errors are O(1/T). This handles adaptive endpoints without conditioning a fixed-interval probability on the stopping rule.

Let r count nonempty probe intervals above U, including any straddler. At most R−r+1 bulk intervals are needed including any artificial final one. Write W=T−4 ln H. Jensen bounds the bulk contribution per bulk class below by

    (1−O(T^−2))(W/T) F((R−r+1)/W) − O(1/T)
    ≥ C + k(r/T−b/√T) − O(ln T/T).

Use the global tangent to convex F at a before expanding. For the terminal population, if the last real endpoint is u, baseline cost is

    1+(1−w)u+2w(1−u)³ ≥ C,

with strict equality condition u=p. Add w times the triple rectangle error. To bound the liminf of the scaled excess it suffices to consider paths of bounded scaled excess above C. The bulk tangent then forces r=O(√T), terminal strictness forces u→p, and the clipped terminal inequality on [U,u] forces r=Ω(√T). Along a subsequence r/√T→v∈(0,∞). Total scaled excess is thus at least

    λ k(v−b) + (1−λ)D/v.

The chosen λ makes its minimum occur at v=y and equal L(b). The uniform-event failure probability is negligible even after scaling. Taking expectations and extracting a fixed assignment proves the claimed adaptive lower. Sol independently derived the b=0 coefficient and flagged the uniform probability obligation.

## Numerical controls

Replay nice -n 15 python3.13 -B test.py all. Python 3.13.12. 543202 terminal cells. At T=10⁸ and b=0 the scaled log-grid upper, terminal triple charge and unsupported excess are 0.209179, 0.207367 and 0.207287 vs prediction 0.207275. At b=−1,+1 the predictions are 0.431809 and 0.099496. The T=100 terminal-only bound on other sizes can exceed three for b=−1. Do not extrapolate this expansion to a 64-row workload. Uniform terminal mesh has coefficient about 0.40135 against optimum 0.39908 before weighting. These are analytic component checks without materializing N. Next translate the priority law to genuinely batched observer calls and compare exact small-instance alternatives.
Evidence manifest SHA-256 6f69d29bfa46490e7ca7e86d6ed4ec89c25ea931ba873bcec2fac8ed4214fd90.
