# Conditional isoperimetric bounds for cumulative misses

The [edge-isoperimetric approach](https://www.cambridge.org/core/books/abs/global-methods-for-combinatorial-isoperimetric-problems/afterword/86767C1ECA524C008C470E4AE001CC61) bounds arrangement cost by summing minimum cuts by subset size. Condition this bound on the critical transition proved necessary for the optimal peak under the endpoint spelling observer of migrate117. For every possible pre-transition mask X and last b, compute every cardinality minimum on X and on the reverse problem restricted to the complement of X plus b. The latter domain excludes both X and b. These include each intermediate step exactly once. Minimize the sum across valid boundaries. Independent layers may be incompatible. The shared recurrence of frontier113 recomputes only changed residuals.

|Pair|Global size bound|Maximal domains|Specific boundary masks|Insertion|
|---|---:|---:|---:|---:|
|402|7006|23742|27374|27733|
|513|5913|21435|24405|24630|
|604|19244|32021|38275|39138|
|615|15359|27102|32847|33302|
|021|105577|142249|cap|161967|

Maximal domains relax each side to the union of possible labels, still charging peak at X. These missed the prediction on all five pairs. Specific boundary masks met it on four, bringing residual gaps below 2.3% of the insertion cost. On histories 120,144,168,192,216,240 the specific mask bounds were 1903,3196,489,485,233,544. The 120 insertion total is certified. On 021 specific-mask recursion hit 650000 stored key terms. Computing only the reverse side per mask gave the same lower bounds as maximal domains on all five. The 021 maximal prefix calculation used 6599145 merges. The 604 specific-mask prefix side used 2279216 merges.

Sol layers132 supplied a connected undirected limitation. Join a line of N cliques on 2m vertices and then N cliques on 2m+1 vertices with m disjoint edges deleted in each larger clique. Order smaller blocks arbitrarily. Order each larger block with one endpoint of each missing edge, then the unmatched vertex, then remaining endpoints. Bridges join last vertex to first of next. Peak is m². Every m-set distributed with sizes t_i costs at least the sum of t_i(2m−t_i) ≥ m² by minimum internal degree, proving peak equality. For q whole blocks choose initial runs of either type. Available sizes fill 2mq plus the interval from max(0,q−N) to min(q,N). These overlap or abut except within O(m²) sizes of the extremes. Whole-block cuts cost at most four, so layer sum is O(Nm+m⁴). Every arrangement costs Ω(Nm³) on the smaller cliques alone. N=m³ gives an unbounded ratio even with a tight independent peak bound. Checked size coverage and larger clique cuts at m=2..8. This example limits the unconditional method.

Private cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d, same pins and graph controls as area131. CPython 3.13.12, from Slot bash "$E/replay.sh" for layers132. Stages exercised separately and wrapper syntax checked. Evidence c83735c8cf43f85b256a166203cb709dae9c81c40bdb9ff79598fef0a8c9f8b8. Next exploit mandatory subsequences and monotone optional digit costs to close the largest gap.
