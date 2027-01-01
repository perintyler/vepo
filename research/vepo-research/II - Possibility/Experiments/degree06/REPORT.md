# Certifying interaction degree without enumerating masks

Round-one Foundations gives isolated-score inference conditional on an exact degree promise. For the single-line rank model, the promise itself can be calculated from the file template. This does not certify any unknown system that merely agrees with the sampled template. The observation is an exact P/F/U indicator on every mask. U is a distinguished value of a total function. Actual unavailable inputs would invalidate this calculation.

## Two exact transforms

For one label v, let A_d count ordered pairs of masks at Hamming distance d with both verdicts v. Denote its indicator by f. For every k, take the alternating sum of f on each k-dimensional coordinate face, square that sum and add over all such faces. Expanding gives

    D_k = sum_{d=0..k} (−1)^d binom(n−d,k−d) A_d.

A pair at distance d lies on exactly that many common faces, since every differing coordinate must be free. Its sign is the parity of d. Every D_k is nonnegative. The largest k with D_k positive is exactly the multilinear degree. Indeed, differences of greater order annihilate all terms, while the variables of a maximum-degree nonzero term yield its coefficient by a full difference in those variables. Use −1 for identically zero. D_1 counts changing edges for this indicator. Summing it over labels counts each categorical change twice.

An independent Sol referee derived the Walsh check. The unnormalized sum of squared coefficients at level k is the coefficient of z^k in

    sum_d A_d (1−z)^d (1+z)^(n−d).

This follows by expanding the squares and choosing coordinates for each character. It is the classical distance transform, as in [Alon and Lubetzky, §3](https://www.ias.edu/sites/default/files/math/csdm/05-06/nalon_graph_powers_delsarte_hoffman_ramsey_and_shannon.pdf). The level sum is 2^n A_0. The reference implementation compares both transforms with an exhaustive butterfly transform and ordinary finite differences. The reviewer cautioned that the counts lack output direction. Complementing a bit preserves the indicator distances. For four distinct real labels even encoded scalar degree can be lost. On the square, values (0,1,2,3) and (0,1,3,2) have identical singleton distance profiles yet their quadratic coefficients are 0 and −2.

## Discovering the distances

For t binary blocks, n bits and a fixed positive rank r, pair the possible supplier variants of rank02. For each supplier constrain its owner and sum earlier per-bit length contributions including repeated occurrences. Process bits in a common order with all consistent choices 00,01,10,11. Retain a count per pair of lengths and Hamming distance so far. Remaining length extrema must allow the rank to fall inside each supplier. This necessary filter can include unattainable lengths and never discards an actual pair. Each existing answer has exactly one supplier. At the end record equal-label pairs and all pairs B_d where both ranks exist. For missing U use inclusion-exclusion

    A_d(U) = binom(n,d) (2^n−2 B_0) + B_d.

A mask has exactly binom(n,d) neighbors at that distance and B_0 counts existing masks. No sentinel table is needed. Let R=min(r,E+1) for E explicitly listed lines and h≤2t the surviving events. After labeling, event work O(tn), DP work O(h² n² R²), sparse rolling storage O(tn+nR²) cells, plus binomial arithmetic for the transforms. The direct face transform uses O(n²) summands and the implemented Walsh cross-check O(n³). Counts require O(n+1) bits, with Python integers. A template change triggers recomputation. This construction combines the released inference premise with the paired supplier compiler. The transform identities themselves are established mathematics.

## Evidence

Ninety-six small cases, 34,649 complete assignments. Zero differences in degree, unnormalized Walsh level sums and aggregate influence. Two larger analytic controls. Across 98 cases the paired algorithm attempted 775,884 transitions. The 96-bit conjunction used 381, with exact degree 96 and only one P. A 20-bit parity control used 117,044 with degree 20 and 10,485,760 changing edges. The transforms have separate costs. A low transition count alone establishes no practical speedup.

The real file from cut01 yielded the following. Degree entries are for P, F, U. P at 231 means contains fn lookup. Other present probes use equality to a closing brace line. All P/F/U values are template-specific. The low-degree hope for the two end ranks failed.

| Rank | Degrees | Essential bits | Changing edges | Pair transitions |
|---|---|---:|---:|---:|
|8|−1,0,−1|0|0|1064|
|231|1,1,−1|1|2048|49268|
|408|8,8,8|8|2544|112891|
|430|−1,1,1|1|2048|29088|
|482|8,8,8|8|1792|3060|
|999|−1,−1,0|0|0|0|

For rank 231, the released Foundations critical-ball formula predicted all twelve n−1-weight P indicators using 13 masks. Ranks 408 and 482 each required 3,797 calls for the generic degree-eight method at radius eight. All targets agreed. These counts apply to the interpolation procedure. The known file template already allows direct evaluation, and this is not a savings claim. With six bits and a three-bit conjunction, all 22 radius-two observations were zero, whereas three of the six targets were one. Our certificate detects degree three and blocks the erroneous premise.

For hidden weighted bit, the reviewer also gave the coefficient formula on a nonempty k-subset S of one-based indices. Sum (−1)^(k−w) binom(k−1,w−1) over w in S between 1 and k. Inclusion-exclusion groups assignments by weight w forced to include w. The full alternating sum vanishes above n=1, while omitting one of the first n−1 indices yields a nonzero term for n≥3. Direct evaluation covers n=2. Thus degree n−1 coexists with a single displacement dimension.

## Replay

Python 3.13.12. Git d6036f206787580a4b0f6d8548b43e1579589ecf, source Delta 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a and research Delta c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae. No new repository edits. Frozen dependencies cut01, rank02 and pivot03. Manifest SHA-256 f79bb429d4d946f42820f8238bef17b795be74e6052678f3a3c7748656ed7c39. Configured Vepo checks tracked separately in gates02. Model costs unknown.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/degree06"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"

Can unknown but stable line-local responses be recovered by proving identity coverage directly rather than estimating the degree of a supplied predicate?
