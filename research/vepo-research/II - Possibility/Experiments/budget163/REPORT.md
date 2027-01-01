# Buy one more order, sometimes replace the first

At each budget k choose at most k whole-file migration orders before demand is known. At a known mixture take the cheapest stored order. Minimize the worst additive peak difference from an unconstrained chooser. On Vepo pair 126 every optimal two-order portfolio excludes every optimal singleton. This is a statement about all feasible schedules. It survives any tie resolution.

|Budget|126 optimum|126 greedy additions|192 optimum|192 greedy additions|
|---:|---:|---:|---:|---:|
|1|140/23|140/23|6|6|
|2|259/59|317/59|2|4|
|3|8/3|109/37|41/46|23/9|
|4|8/5|8/5|2/5|2/5|
|5|12/11|12/11|0|0|
|6|13/15|13/15|0|0|
|7|2/7|2/7|0|0|
|8|0|0|0|0|

Greedy starts with the compiler's minimax representative and adds the single best remaining order, ties by index. 192 admits an optimal ranking by changing the first tie choice. On 126 path indices in compiler160 are zero based. The unique winning representative masks for k=1,2 are 64 and 136, disjoint. The least possible maximum excess regret of a ranking relative to the optimum at each size is 13/15. Compute this by taking the maximum of current excess and minimum predecessor excess, starting at zero. Mapping any ranking to its pointwise representatives in first occurrence order and appending unused representatives cannot worsen any prefix. Sol nested163 confirmed the transfer. The forecast below one by four failed on 126. On 021,604 and 216 budget one regrets are 2,2,5/4, then zero. Eleven other pairs need just one choice.

## All budgets together

Split the simplex by every pairwise tie of the prefix vectors in the compiler's full representative list. On each cell closure the regret of any fixed menu is linear, so test every arrangement vertex. At each vertex sort individual regrets high to low. At each rank put that value in the bin of the prefix mask, keeping the maximum. For a menu S, the greatest value in any bin whose mask contains S equals the worst regret of S. Indeed such a value lower-bounds every member's regret at the depositing vertex. Conversely the smallest regret among members at each vertex is deposited when the last member is included. This also handles ties.

Use a max [superset transform](https://www.cs.helsinki.fi/u/mkhkoivi/publications/sicomp-200Y.pdf) with one pass per representative, replacing the usual sum by maximum. Evaluate n2^{n−1} updates after sorting, where n is the number of representatives. On 126 at 3452 vertices, 79396 form evaluations and only 213 occupied bins suffice before 53248 updates. An independent affine intersection routine and direct per-vertex menu evaluation confirmed all 8191 answers with 28275332 menu visits. Discovery of the original 13 representatives, pair intersections, sorting, exact arithmetic and verification are additional work. No timing claims. Exponential in list size.

## Approximate portfolios require a smaller exponent

For fixed d≥2, positive integer mass bound M and additive tolerance 1≤δ≤M, the worst minimum size is Θ_d((M/δ)^{d−1}). The upper bound uses a denominator K=ceil(2M(d−1)/δ) grid on the simplex. Round the first d−1 coordinates down, assign residual to the last. Total variation is at most (d−1)/K. Any order and the optimum each change by at most M times that distance since each prefix vector lies in [0,M]^d. Storing one optimum per grid point suffices.

For a matching lower bound take d−1 stars as in forest162. Each has heavy leaves 2N·1 ± N e_i and identical-profile additional leaves with all subset sums from zero through 2N. Total mass 6N(d−1)≤M for maximal such N. Opposite heavy sides give peak 3N+|Np_i+z_i| for integer z_i between −N and N. Same heavy side costs at least 4N. At grid points Np_i=t_i multiples of floor(2δ)+1 for i<d and sum t_i≤N, optimum is exactly 3N by sequential stars. For δ<N an order within tolerance must split the heavy leaves and fix z_i within δ of −t_i. No one order works for two different grid points. Their count is binomial(floor(N/(floor(2δ)+1))+d−1,d−1). For δ≥N or tiny M a constant lower bound suffices. Tiny constructions for d=3,4 check separation and attainment. Subunit tolerances remain open.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a, same sixteen order_pairs.json controls and syntactic weights as compiler160. CPython 3.13.12 from Slot bash "$E/replay.sh" for budget163. Stages exercised separately, syntax checked. Evidence 7b7d41886e62777c093078bf74a9752f174e51fb245304fa54d439a83b31fbca. Next revisit whether adaptive optimization can select source compositions themselves under a realistic observation.
