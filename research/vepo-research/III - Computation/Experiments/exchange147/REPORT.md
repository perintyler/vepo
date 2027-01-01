# Trading successful retrievals for repeated failures

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Fair independent private statuses, first-loss feedback, all singleton payloads required. Use a deterministic row-local policy shared by every row, with k≥2 successes and R repeated diagnostics allowed on each mask. The dictionary of all possible ordered lists contains at most 2^(p−s) entries, s=floor(p^a), 0<a<1 fixed. For 1≤B=k+R−2≤p set

    D = s/log₂(p/s),   c₀=D,   cⱼ + 2^cⱼ = cⱼ₋₁.

The inverse exists uniquely on the reals. **Uniform claim.** The minimum expected submitted positions are

    p/2 · (log₂ p+c_B) + O_a(p),

uniformly in both caps. The schedule also fits the limit on physical calls at saturation. Constants of order p matter on real examples. In particular this claim has little precision at linear B. No analogous equivalence of transport, delivered bytes or peak memory is asserted.

## Interpreting the recurrence

For fixed positive B the correction equals the B-fold iterated logarithm of D to O_B(1). A naive continuation of the iterated logs that stops at a constant fails, as Sol independently showed by a construction with about twice log-star p repeats. Let τ be the first nonpositive index. Then c_τ lies in [−1,0], and zⱼ=2^(−cⱼ) increases by zⱼ(1−2^(−1/zⱼ)) between 1/2 and ln 2 thereafter. Thus c_{τ+t}=−log₂(1+t)+O(1). This covers the transition itself without locating τ approximately.

## Lower bound

First take B≤√s. Call an appearance short if its entire submitted length is below d=floor(D/(16(B+1))). An extra is a success or a repeated diagnostic. On all but a 2^(−Ω(s)) fraction of masks no short call can follow B short extras. Otherwise make the fresh positions of this next call healthy. With the earlier transcript unchanged it now spends another short extra. The total extra allowance is B+2. At most one other successful list anywhere in the trace can supply healthy records outside these B+1 short lists. As in one146 the original healthy mask lies in a Hamming ball of radius (B+1)d around some dictionary set or the empty set. The union bound with log₂ ball volume ≤ log₂(1+t)+t log₂(ep/t) at radius t proves the estimate.

Use the same recurrence with x₀=d/2, index j equal to B minus the number of short extras, floored at zero. At u unknowns set

    Fⱼ(u)=u(log₂ u+xⱼ−C)/2

for a sufficiently large absolute C. Stop charging upon u≤log₂² p, including completion with potential zero at u=0. The terminal potential is bounded above by O(d log² p)=o(p) for fixed a<1. Avoid clipping negative potentials in this argument. The mean exposure per call is ≤2 by [cascade stopping](https://proceedings.mlr.press/v37/kveton15). The maximum expected decrease at unchanged j is at most max(0,log₂ u+xⱼ−C+log₂ e), by the derivative bound. Long calls cover this since d≫log p. At j=0 give every short call artificial cost d. The expected subsidy is at most d(p+B+2)2^(−Ω(s)).

For a short call with j≥1 let q be the number of fresh positions before the earliest known missing path, or throughout if none. The extra branch has probability 2^(−q) and leaves u−q unknowns. There the change of index raises the potential by (u−q)2^xⱼ/2 exactly. When q≤u/2 the cost plus this expected change is at least

    q + (u/4) 2^(xⱼ−q) ≥ log₂ u+xⱼ−O(1).

When q>u/2 the width suffices since xⱼ≤O(log p) and u>log₂² p. This proves the lower bound by telescoping. To replace x_B by c_B, the inverse of y↦y+2^y is 1-Lipschitz and equals log₂ y+O(1) for large positive arguments. For B=1 the starting values differ by a constant factor. For B≥2 their logarithms differ by a bounded factor since d≥Ω(√s/log p). Thus after two applications the difference is uniformly bounded, and stays so.

For B>√s use Jensen as in one146. Mean appearances N≥p/2 and expected extras ≤B+2 imply expected cost ≥N log₂(N/(B+2)). For B≤p/4 this implies at least p/2 · log₂(p/B)−O(p), and for larger B this last bound follows by nonnegativity. Since τ=O(log p) by the first inverse and subsequent decrements before crossing, this gives the claimed bound.

## Causal upper bound

Use the one146 start. With S=s+2 submit the first S. On success do full suffix retry at expected contribution ≤p²·2^(−S). Otherwise retain the known missing index. In the main phase use the R repeat slots first, then the k−2 spare success slots. With j of these B slots left, u fresh positions in an increasing suffix, take the next

    q = min(u,max(1,ceil(log₂ u+yⱼ)))

fresh positions. Here y follows the recurrence from y₀=K D with K a sufficiently large fixed constant. Include the sentinel last during repeat slots. Advance through the first failure or the full q fresh positions. On the latter branch spend one slot, remembering any delivered records. The remaining fresh set is still a suffix. At u=0 collect all outstanding healthy positions in two balanced halves. If j reaches zero first invoke the two-success cover of distortion144, skipping previously delivered positions in every pending set. Its center count applies to any outstanding subset of its prefix. If the prefix of m=O(p/log²(p/s)) is not yet exposed then u≥p−m and the early overhead O(ms) is O(uD). Thereafter each discovery call costs O(D+log p)=O(D). The rare early success and final collection contribute O(p) as before. Thus from any such history the fallback costs at most K uD/2+O(p) in conditional mean. It occurs only once.

Use Pⱼ(u)=u max(0,log₂ u+yⱼ)/2. At unchanged index the expected drop is at least (1−2^(−q)) max(0,log₂ u+yⱼ). This covers q+1 to an absolute additive constant even on clipping. The conditional mean surcharge for changing index is at most 2^(−q)(u−q)2^yⱼ/2 ≤1/2, zero for q=u. At most p main calls occur. Terminal costs are covered by P₀ and O(p) once. Changing y₀ by a fixed factor changes y_B by O(1) for B≥1. The negative part of log₂ p+c_B is bounded for B≤p by the z recurrence. Potential nondecrease in the initial fresh count and this comparison give the upper bound.

Schedule main queries by increasing prefix and identical list, with O(p³) possible groups from prefix, width and sentinel. Terminal balanced collections contribute ≤2·2^ceil(p/2) calls. Fallback discovery contributes ≤(p+1)2^m. Merge all final retries by decreasing list length. Their lists omit the first S or retain a fixed cover center there on the m-prefix, giving ≤2·2^(p−S) together. This fits the stated ceiling eventually. The algorithm stores the B real thresholds, an O(p) row state and buckets for realized requests. Exact real arithmetic is unnecessary. Inverting by bisection with per-step absolute error ≤1/(B+1) keeps the accumulated width error bounded by nonexpansion. A constant width error affects the potential argument by O(1) per step.

## Bounded checks

Python 3.13.12. The first test.py stopped on a shadowed table variable and remains as evidence. Run nice -n 15 python3.13 -B on redo.py and bellman.py. The former uses a conservative fixed S fallback with Q=3, the recurrence from D and all B≤6 splits through p=10,12 on the full cubes. 1433996 appearances. At p=12,s=3 a single spare success used 28.0051 positions and 349 calls, one repeat 35.5896 and 418, zero spares 33.4805 and 354. With six spare successes versus six repeats the costs were 18.4604 vs 31.1328, and 171 vs 309 calls. The smaller resource can be left unused if the heuristic loses. These are feasible examples, not finite optima. bellman.py tested 341544 transitions on representative counts, widths and indices through 1024, including negative corrections. It checks local potential inequalities in floating arithmetic. No timing or native execution.

Lean candidates include the two adjacent potential inequalities and the short-extra Hamming certificate. The next practical test must price actual transport and repeated failures, since leading position equivalence hides divergent traffic at deployment sizes.
Evidence manifest SHA-256 c8eb82ef68ee7b2cec3d47dd25ecae44b40a68565ae15aa6672cb8e58f6ab69a.
