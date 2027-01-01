# Charge a shared packet or exclude its users

For every fixed donor of packets176, determine the least bytes for any batch of each size, count all minimizing batches and return the least numerical query mask on ties. The query catalog and prices are unchanged. Ignore the common 64+2k during optimization. All 18 tables completed including the four previously refused. This is a decomposition for weighted [minimum p-union](https://arxiv.org/pdf/1605.04284) applied to exact framed answers.

For remaining roots M and positive charges on nonempty supports, merge equal supports. Split the incidence graph into components, including one free group for all isolated roots. Min-plus convolve local rank arrays, multiplying counts and adding products on ties. Isolated roots contribute binomial counts. For a connected component pick a maximum-size support H. Either lift its charge unconditionally and remove this term, or pay nothing and exclude all of H, intersecting every other support with the remaining roots. Take the pointwise minimum at equal ranks. A set missing H in the charged branch is strictly beaten by itself in the exclusion branch. Every true set occurs at its actual price in one branch. Thus tie counts add without overlap. When H is universal it contributes exactly at positive ranks. Rank zero is a useful check of the strict inequality, as Sol's zero-weight singleton double count shows.

Memoize by root mask and normalized charges. If b non-universal branching steps suffice per root along any recursive path, a coarse bound is polynomial in roots and packets times 2^b. For any one root the component split sends it down at most one child. Each path strictly reduces roots or terms. Rank joins are at most quadratic each, with polynomial-bit counts. Unbounded b is possible and general hardness remains.

|Previously refused|States|Rank cells|Join products|Optimal bytes at floor(n/2)|Ranks greedy loses|Largest excess|
|---|---:|---:|---:|---:|---:|---:|
|021 start 0|1055|57678|472245|10924|665|452|
|604 start 0|4219|134524|1605055|1445|424|3750|
|604 start 1|472|14022|115593|1053|341|3842|
|513 start 0|2369|72960|851437|1025|430|1405|

The 466-root first start of 604 used 1082972 component intersections and 931141 filter checks in addition to joins. The finite success reflects actual separation and caching, with a distinct operation mix from residual diagrams. The cheap greedy comparator repeatedly adds the least extra charge, ties by lowest bit. Exact agreement on costs and counts with all 14 completed decision diagrams. Compared costs, counts and least masks on 19386 tiny subsets, verified all 18 real arrays by rescoring every witness and checking cardinalities. No claim that choosing useful real queries is equivalent to maximizing their number.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a. Same inputs as packets176, CPython 3.13.12 from Slot bash "$E/replay.sh". Stages exercised, wrapper syntax checked. Evidence cfbc8766bde86e654e7283344ed8b0402375fbab0e91a70acde46bebce1dc1e7. Next unify multi-donor minima without duplicate batch counts and test whether both starts actually matter.
