# Minimize total misses subject to the optimal peak

Given the certified peak, minimize the cumulative number of missed roots across the entire order. Each varying root contributes last position of any new read minus first position of any old read, nonnegative by shared reads. This includes ordinary minimum linear arrangement when endpoint masks agree and have size two. On the five development revisions, repeated [best insertion](https://jesussanchezoro.github.io/publications/duarte2018a.pdf) preserving the peak wins materially over the earlier peak-only witnesses.

|Pair|Starting total|Insertion local minimum|Unconditional layer sum bound|Largest principal block|
|---|---:|---:|---:|---:|
|402|30415|27733|7006|25|
|513|30586|24630|5913|24|
|604|43773|39138|19244|42|
|615|37702|33302|15359|40|
|021|197587|161967|105577|94|

The bound sums independent cardinality minima from bucket114. Split the local order just before and after the critical last digit of tight122. Within each interval find a minimum of f(Y)−λ|Y| by a cut with λ the endpoint slope. Old activation arcs charge for any selected bit and new discount arcs reward all selected. Split strictly below the chord and recurse. This gives a principal decomposition related to [submodular scheduling](https://arxiv.org/abs/1607.07598). Stable sorting the eleven local orders accordingly retained both total and peak. The biggest segments exceed half the dimension on four development cases.

For any such minimizer S, stable partition putting S first cannot increase total. For a prefix A union B with A in S, B outside, diminishing returns and optimality give f(A union B) ≥ f(A)+λ|B| and ≥ f(S union B)−λ|S minus A|. Match the prefix ending at each digit to its counterpart after partition and use the first inequality for S digits and second otherwise. Every inversion contributes +λ and −λ once. This proves a lower bound by computing unrestricted optima within segments, even when a peak constraint remains. Sol area131 independently supplied the proof but incorrectly extended it to maximum cost, reversing a diminishing returns inequality. Take f=x_a+2(x_b+x_c)+100[x_b differs from x_c] with λ=1.5 on a fixed-sink cut. The unique minimizer is {a}. Stable partition changes b,c,a to a,b,c, raising peak from 102 to 103. Verified along with 72 random small synthetic cases for the sum, seed 13101.

For earlier pairs use exact subset DP on maximal sides through 18 digits. Obtain every tight boundary mask's best prefix and reversed suffix by adding the cost of each legal endpoint to the minimum value among its immediate predecessors. Sum across sides and minimize across the unique transition per permutation. Results 120,168,192,216 give 1903,493,495,242. These equal insertion except 192 which improves 504 to 495. Costs include each prefix once since endpoints cost zero. 144 and 240 skipped for width. Max 6690816 zeta updates. Insertion on 021 took 78 improving rounds and 35557532 charged incidences including the terminal round. No time claims, compilation or execution assumptions.

Private cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d, frozen inputs from migrate117 and peel119. CPython 3.13.12, from Slot bash "$E/replay.sh" for area131. Stages run separately and wrapper syntax checked. Evidence aa3a7d6a18aed9dbef5685f3e4e92953084db0bb4f489370f7f9e67f7763f46a. Next use conditional layer bounds over all critical boundary masks, then exploit any near-nesting.
