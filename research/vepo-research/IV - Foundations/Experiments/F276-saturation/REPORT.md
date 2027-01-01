# An exact law for two rounds on any fixed number of dense chains

There are m≥2 known chains of equal length, N actions total. Every w consecutive positions of the hidden interleaving meet every chain. A test proposes a vector of prefix counts. It passes just for a true prefix. Failure names an earlier missing and later included label separated by at most w positions. The static choice among valid explanations is arbitrary. This model has **no parity constraint**. Fix m and take any fixed sufficiently large w depending on m.

Define D as the unique positive solution of

    D + 2 Σ_{j=1}^{m−1} min(1,2^(j−1)D) = m−1.

Put y_j=min(1,2^(j−1)D), z=Σ y_j, x=z+D. Then optimal two-batch total work has order

    Θ_m,w(N^(1+z)) = Θ_m,w(N^((m+1−D)/2)).

This holds for randomized recovery with success ≥2/3 per instance. A deterministic upper bound includes every true prefix. For m=2…7 the exponents are 4/3, 13/7, 12/5, 44/15, 107/31 and 123/31. The lower bound is distributional, with the tie policy fixed before any query. This extends F273 to more chains. The distinction from [comparison merging](https://epubs.siam.org/doi/abs/10.1137/0221004) is that a failed cut supplies only one checker-selected witness. The upper relies on the finite hitting argument in F275.

## Saturating the upper bound

Use T=N^x and d_j=N^y_j. Apply the representative probes of F275 only up to the first saturated scale, excluding all indices with y_j=1. For an unsaturated j where the j-th smallest cutoff gap first exceeds its scale, the earlier gaps satisfy the same square-root separation required by F275. Its bound for this case is

    O(N T ∏_{i<j}d_i / d_j) = O(N^(1+z))

since y_j−Σ_{i<j} y_i=D. If all unsaturated gaps are small then every other gap is at most N automatically. Direct counting gives O(N ∏d_i)=O(N^(1+z)). No test at a saturated scale is needed. First-batch work is O(N^(m−x)), which equals the second bound. For m≥5 ignoring the physical length limit in the initial optimization loses precision.

## The hidden marked column

Choose L a power of two proportional to N with L≤N/(8m), taking the largest such power. Use central columns numbered 0,…,L−1, each normally visiting chain 1 then m,m−1,…,2. Independently choose each chain's initial offset uniformly from [L,2L]. Emit these prefixes before the columns and complete the chains afterward. Fill the exterior in rounds, one visit per chain with any extra visits distributed as evenly as possible, as in F273. The initial and final per-chain totals have bounded ratios.

At level j use aligned column blocks of power-of-two length s_j=Θ(N^y_j). Use s_j=L for a saturated scale. For unsaturated scales take a power of two at most L^y_j within a factor two of it. Thus the blocks are nested, repeated saturated scales are identical, and all distinct successive sizes have diverging ratios for large N.

Pick a column t uniformly among those in the middle half of its block at every level. There are Θ_m(L) such columns, since each new distinct dyadic condition fixes the relation of two binary digits disjoint from those of every other distinct condition for large N. Choose u_j independently and uniformly from 0,…,floor(s_j/8). In the block containing t at level j, alter only visits to chain j+1. Duplicate its visit in each of the first u_j columns. Omit its visit in the last column and every other one going backward until u_j visits are removed. The total in the block stays fixed. At the marked column all these offsets are on their constant central portions.

Use a fair bit to exchange the adjacent 1 and m visits in column t. All changes are within columns. Every two consecutive columns meet all chains and no column is longer than 2m. Thus density and the edge lengths below hold, for example at w=100m. Every specified occurrence has a fixed public chain index. The baseline has the same exterior choices, zero offsets u_j and no exchange.

## Preventing leakage across projections

First handle queries crossing any boundary of the exterior pieces and the central word, as in F273. At an omission to the left and inclusion to the right, use the last left label of the omitted chain and first right label of the included chain. They are known from fixed totals and near the boundary. If a cut lies inside an exterior, use its fixed order. For cuts within the central word subtract the exterior counts.

At each level j inspect the counts on chains 1,…,j+1 for a crossing of a level-j block boundary. These projections have fixed block totals because every smaller alteration is entirely contained in a level-j block. The last-left and first-right rule therefore returns labels independent of every secret choice after the offsets of the exterior. Fix all priorities. If a crossing occurs at any level, answer it before proceeding.

Next examine projected dimensions 2 through m in increasing order and at the first invalid projection return an adjacent projected violation. Its physical distance is bounded since chain 1 appears in every column. At full dimension inside the marked top block, prefer a violation common to the two bit variants whenever both fail. Choose ties consistently. Such a common violation exists at distance at most two when both fail, since the common comparisons order everything except the exchanged pair, including both incident alternatives. This priority is only needed at full dimension. The lower projections are identical on both bit variants. If all projections are valid, return pass.

For a first reply to differ from baseline there must be some j such that the counts on 1,…,j+1 lie within the marked level-j block and those on 1,…,j form a prefix of the baseline projection. Indeed until the first difference, a projection outside the marked block uses the unchanged order there and the marked block is either wholly included or wholly excluded. An earlier invalid projection already supplies the identical reply. The extra final tie priority operates only on the stated exceptional set or after an earlier difference. This proves the condition even for queries at a block boundary.

For each j the first j counts have O_m(s_j) prefix choices in that block. The next count has O(s_j) choices. Higher counts are confined by the absence of boundary crossings to O(s_k) choices at each level k>j, using the shared first-chain count. If a count is exactly on a boundary, either incident block can be allowed. Thus for fixed marked column the number of exceptional local count vectors is at most

    O_m(Σ_j s_j² ∏_{k>j}s_k) = O_m(N^x).

The inequality follows from 2y_j+Σ_{k>j}y_k≤x, including the capped scales. A prescribed global query can realize each such vector at only one translation by the independent exterior offsets. So any first query has probability O_m(N^(x−m)) of a departure from the baseline.

## Separating the bits

Compute the second batch using the baseline transcript and the algorithm's coins. Given exterior offsets this list is independent of t, the u_j and the bit. For any fixed choice of those parameters other than the bit, differing answers require one of the two intermediate prefix sets across the exchanged pair. The boundary rule and lower projections cannot distinguish the variants. A differing full cut lies in the marked top block because the exchange is internal to it.

After subtracting exterior counts the two intermediate vectors are exactly

    (t+1−bit, t+u₁, …, t+u_{m−2}, t+u_{m−1}+bit).

As Sol nested276 stressed, this decoding uses the central portions of every offset. It would be invalid on arbitrary prefixes. Each test can therefore separate at most two parameter choices among Θ_m(N∏s_j)=Θ_m(N^(1+z)). A first-batch departure or a separating second-batch query has probability O_m(Q/N^(1+z)) by the two union bounds. Without either event the bit is hidden. This proves the claimed lower.

## Validation

Run python3.13 -B test.py here, seed 276. Integer and exact rational checks cover m=2…81. All count vectors were tested for the three prescribed small central configurations through m=4; two larger configurations with 32 columns used sampled vectors. The script checks count preservation, diagnostic span at projected boundaries, agreement of the initial projected reply outside the exceptional region and common violations when the two raw full replies differ and both fail. The largest sample had 3712 distinct separating vectors. It is a structural control, not an exhaustive validation for arbitrary sizes. Pre-reserved and used 443752 units. Inference unknown. EVIDENCE.sha256 digest c3f2432e80a04eac802e27b2434136a0f63c40ba889f00ff32eeaf21164dc7d7. Saved ac8746131a26c02041c151141d32c2e860443c0d5569ce7a5db33cce5e788293, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged.

Next distinguish the sharp exponent from usable test plans. Can the compressed-mask net be constructed efficiently and checked independently, and what does a realistic budget buy at small sizes?
