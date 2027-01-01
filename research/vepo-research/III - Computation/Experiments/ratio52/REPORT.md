# Ordered-path rounds when a leaf can hide many choices

Keep the unknown read-once decision tree and ordered replies of path51, frozen report b1e243a92c779429fc83d13637bf77459226f5cb30df52fdf20148703ac693ce. Reference rank47 be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb op3194, model only. Every leaf has ≤f free bits. All leaves must be observed exactly once by simultaneous batches depending only on earlier replies. R_f(d) denotes deterministic worst rounds with unlimited parallelism and preprocessing. Write log for base two, L=log f. For d≥2f define

    Δ = [3f/2 + log* (d/f) − R_f(d)] L/f.

Uniformly as f grows, the liminf of Δ is at least 0.35357 and the limsup is at most 0.45483. Thus the leading term includes a genuine negative correction of order f/log f. This is finer than just the factor between unknown order and known order (the latter costs f+1). The constant is unresolved. The log-star term can be isolated up to additive O(1) relative to R_f(⌈Kf⌉) for sufficiently large fixed K and d≥⌈Kf⌉. Replacing this baseline by R_f(2f) fails by an unbounded amount.

## Setup

In any untouched m-dimensional branch a legal batch consists of N binary rows, pairwise distance >f. Its strength is the largest t such that every t columns realize every binary pattern. Strength t means a reduction of t+1 dimensions on the worst remaining branch. Indeed the largest missed face has dimension m−t−1. As proved in path51, each missed face can be isolated by testing its fixed coordinates first, whereas the exposed ordered paths only leave untouched subtrees on missed faces. Thus with t(m) the maximum strength under separation,

    R_f(−1)=0,     R_f(m)=1+R_f(m−1−t(m)).

R_f is nondecreasing with increments at most one by restriction and by probing one representative. For m≤f only singleton batches are allowed. For m>f antipodes give t≥1. The strength notion and the balanced-column families below are standard in [binary covering arrays](https://arxiv.org/pdf/1111.0587), including classical strength-two extremal constructions. Our bounds connect strength under a separate minimum-distance condition with *rounds* via this recurrence. No claim to resolve extremal covering array constants.

## The first three-coordinate reduction

Count pair distances by columns. Each contributes at most N²/4 to the sum, so

    N(N−1)(f+1)/2 ≤ mN²/4,     N≤2(f+1)/(2(f+1)−m)  when m<2(f+1).

This is the elementary Plotkin bound. For strength two columns are incomparable subsets of the N rows, giving m≤binom(N,⌊N/2⌋). A random maximal chain meets at most one column and meets each with probability at least the reciprocal of this bound. Thus near m=2f one needs N≥L+½log L−O(1). Together these force t=1 between f+1 and 2f−2f/(L+½log L−O(1)), inclusive with a sufficiently large constant and integer rounding.

Conversely take even N=L+½log L+O(1) large enough to have ≥2f balanced columns modulo complement by Stirling. Select m without replacement uniformly among them using representatives with first bit one. Any two give all four patterns because they are distinct, balanced and noncomplementary. For a fixed row pair the number of differences has mean mN/[2(N−1)] by symmetry before orienting columns, variance ≤m by sampling without replacement. Throughout

    2f−2f/(L+½log L+C) ≤ m ≤ 2f

for C sufficiently large this mean exceeds f by Ω(f/L²). Chebyshev and a union over O(L²) pairs give simultaneous success for large f. Hence the threshold for improvement from two to at least three lies in a strip described by 2f−2f/(L+½log L+O(1)). No monotonicity of t(m) itself is required.

## Integrate improvements over the descent

Between 2f and f, a step of length t+1 saves 1/2−1/(t+1) rounds per dimension versus antipodes. This equals the sum of 1/[j(j+1)] for j=2 through t. Every step has length O(L) here since 2^t≤N≤f+1. The crossing below f costs O(1) rounding, as the final steps have t=1. Each layer j therefore contributes proportionally to the total lengths of steps starting at strength ≥j.

For an upper bound on that length, fix j−2 columns. On each of the 2^(j−2) patterns the remaining columns form a strength-two array. Hence N≥2^(j−2) log(m−j+2). For m>f and j≤log(f+1) the logarithm is ≥L−1 eventually. Combining with the distance bound, all such starting dimensions lie within 2(f+1)/[2^(j−2)(L−1)] of 2f. The total length is at most this plus O(L) for a crossing step. Consequently the normalized savings are at most

    Σ_{j≥2} 2 / [2^(j−2) j(j+1)] + o(1) < 0.45483 + o(1).

For the lower bound the j=2 layer contributes at least 1/3−o(1). For each fixed j≥3 set b_j=−log(1−2^(−j))/(j−1). For any fixed 0<b<b_j all starting dimensions m from 2f−2bf/L to 2f admit strength j. Choose b<b′<b_j and even N=L/b′+O(1). Generate m+⌈f/L²⌉ independent uniform balanced columns. For any j columns and pattern, the chance it is missing is ≤(N+1)^j(1−2^(−j))^N by conditioning fair columns on balance, using central binomial probability ≥1/(N+1). Expected missing pattern instances are O_j(f^j (N+1)^j (1−2^(−j))^N)=o(f/L²). With probability tending to one remove one column per miss and discard further columns as needed to leave m. All remaining j-sets already covered all patterns. Each row-pair distance before deletion has mean above f by Ω(f/L), variance O(f). With high probability all pairs exceed f by more than the entire surplus, again by Chebyshev and the small number of row pairs. Separation survives even adversarial deletions.

Thus the top 2bf/L dimensions all qualify for that layer. Only O(L) length can be lost at a boundary. Sum over any fixed finite number of layers and then increase the cutoff and let the b values approach b_j. This yields a normalized lower bound

    1/3 + Σ_{j≥3} 2 b_j / [j(j+1)] − o(1) > 0.35357 − o(1).

Using 16 layers already certifies the displayed rounded lower value and a geometric tail on the upper sum certifies the upper. The notation here means a bound on the liminf and limsup. The distance count, slicing and telescoping savings identity are Lean candidates.

## Uniformity above 2f

For 2f+f/L²≤m≤⌈Kf⌉ write x=m−2f. Take N=⌊exp(c x²/f)⌋ independent uniform rows for sufficiently small c depending only on K. For a fixed pair the probability of distance ≤f is ≤exp(−x²/(2m)) by the binomial tail. Union over pairs succeeds with probability tending to one uniformly. Put t=⌊(log N)/2⌋. Missing any projection costs probability at most 3^m exp(−N/2^t), tending to zero uniformly. Hence the descent can reduce dimension by Ω_K(x²/f) per round. The dyadic band [x,2x] of excess costs O_K(1+f/x) steps, totaling O_K(L²) to the cutoff. The remaining width costs O(f/L²+1) steps. Monotonicity therefore bounds the whole increment above R_f(2f) up to Kf by o(f/L).

For m≥Kf write V_i for a radius-i ball size. Disjoint radius ⌊f/2⌋ balls imply density ≤1/V_{⌊f/2⌋}. Average on faces and use binom(m,i)≥(m/i)^i to force a missed face of dimension ≥c₁ f log(m/f). Conversely, mark independently with probability 1/(2V_f) and retain marks isolated to distance f. A face of dimension h has ≥2^h/V_{2f} greedy witnesses at mutual distance >2f. Their survival events are independent with probability ≥1/(4V_f) each. Choose h=⌈C f log(m/f)⌉. For C sufficiently large then K sufficiently large, h≤m, and V_i≤(em/i)^i gives 3^m exp(−2^h/(4V_f V_{2f}))<1. This hits all h-faces.

Thus above K the optimal dimension update divided by f is between c₁ log z and C′ log z, z=m/f. Take base-two exponential towers E_{i+1}=2^E_i with sufficiently large constant E₀. For u≥2C′, 0<v≤c₁/2, the upper update from uE_i falls below uE_{i−1}, and the lower from vE_i stays above vE_{i−1}. Choose vE₀>K. The bounded interval above K and below uE₀ takes O(1) steps since C′ log z≤z/2 there for large K. This proves the additive log-star tail relative to ⌈Kf⌉ and hence uniformity of the displayed Δ bounds. The intermediate window cannot simply be erased at unit precision.

## Crossing obstruction from independent review

The Sol audit confirmed the order of the deficit, supplied uniform tail details and found the following obstruction. For 2f≤m≤2f+⌊√f/2⌋ represent each row by its unit sign vector. Distinct rows have inner product at most a=1/(2√f). Let P(x)=(x−a)(x+2a)². Off-diagonal terms are nonpositive. The cubic and linear moments summed over all ordered pairs are nonnegative as squared norms of sums of tensor powers, and the quadratic moment is at least N²/m by the trace inequality. Expanding gives

    N P(1) ≥ N² (3a/m − 4a³).

The coefficient is Ω(f^(−3/2)), so N=O(f^(3/2)). Each descent step in this interval is at most O(log f) from 2^t≤N. Traversing it costs Ω(√f/log f) rounds with at most O(log f) undershoot charged against R_f(2f). Thus a formula using R_f(2f)+log*(d/f)+O(1) for all d≥2f is false. A sharp crossing estimate remains open.

## Controls and scope

Python 3.13.12, seed 521219. Run python3.13 -B batches.py | diff - first.txt and python3.13 -B constants.py | diff - constants.txt. Verified all patterns on column pairs in five full balanced constructions for 4 to 12 rows and sampled three-quarter subsets where m≥3. At N=12 all 462 columns gave distance 252 for all row pairs. A sampled 346-column subset gave minimum 180 and maximum 198. Repeated and complementary columns failed coverage as expected. Translation-normalized exhaustive small batches confirmed strengths through dimension four. First harness charged 203691 candidate, row and projection units plus fixed 49 layer updates and seven dyadic counters (under the separate 30000 allowance). Printed series values are numerical checks. No timing, native build or inference-cost claim.

Preparation can dominate. Enumerating balanced columns for fixed strength near the threshold takes polynomial work in f since N=O_j(log f), plus checking all column sets of that fixed strength. The large random batches above the window can require exponential storage and verifying every pattern by brute force can cost far more than the useful probes. The theorem optimizes synchronous depth. Next determine the work and depth actually attainable with compact preparation and limited parallelism.
Evidence manifest SHA-256 650c10dff91fd0961b3e41f1b35f3afda670e23598d60ca17fd4d144367670a1.
