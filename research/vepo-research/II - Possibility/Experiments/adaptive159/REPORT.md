# Minimum portfolios for the whole workload triangle

One to eight legal migration orders suffice and are necessary per revision pair to minimize peak weighted spelling misses for any convex mixture of uniform, CLI and log demand. The mixture is known when choosing an order and held throughout the migration. Same sixteen Vepo Git controls and whole-file lexical groups as atomic148, workload155 and robust157. No total tie-break. These are exact finite results on constructed workloads. No production traffic, binding or build claims.

|Pair|Minimum orders|Proof before menu minimization|
|---|---:|---|
|126|8|13 terminal labels among 8576 ideals|
|192|5|433 crossing nodes, ten added orders|
|216|2|2 terminal labels among 77824 ideals|
|604|2|87 crossing nodes|
|021|2|112 crossing nodes|
|Eleven other pairs|1 each|robust157|

The eight orders on 126 refute restricting the menu to one optimum per input workload. On 021 the two undominated vectors are (2360,680,5199) and (2370,678,5209). For p=(uniform,client,log) the second wins exactly when client exceeds 5/6. Each stored order needs one dot product there. On 126 each needs two. Index construction also includes all acquisition, masks, earlier candidate generation and proof. For example the 021 crossing used 1622852 bitset construction probes. No speed claim.

Like [Buchheim and Kurtz](https://optimization-online.org/wp-content/uploads/2014/11/4667.pdf) we defer selection among precomputed solutions until weights are known. Here require pointwise optimal bottleneck cost and minimize cardinality. First obtain a finite list so that for every order some listed order is pointwise at least as good. This stronger property allows replacement of each member of any menu by a listed one without increasing size. For 126 and 216 use envelope158. Otherwise at every crossing branch of robust157 find a single stored order whose every maximal vector is dominated by a convex combination of the two forced vectors for that branch. This implies that order is pointwise no worse than every completion. On 192 initial orders failed. When a complete uncovered edge is found at pivot bit 128, split existing legal orders by membership on either side and insert pivot. Only accept if the resulting order passes the domination test. Every closed branch retains a witness even after adding more orders. On 192 ten new orders suffice. Filtering to five by dominance preserves replacement. Original file masks and lexical implications verified in third stage.

For each distinct vector v, partition the triangle by lines p·v=p·w for every distinct other vector w. Between intersections on each line and each simplex edge, take the midpoint with an infinitesimal displacement to either interior side, comparing affine values lexicographically. Each full-dimensional polygon has a side, so this visits every necessary sign pattern. Where v is optimal collect the set of all attaining labels, determined entirely by comparisons with v. Any exact menu hits each set. Conversely hitting each covers a dense set and finite minima of continuous functions are continuous. Sol menu159 confirmed both steps and replacement. Every hit constraint here is singleton. On 126 the algorithm used 4366 sample probes and 100418 form evaluations. In general the menu hitting problem can require exponential search.

Private f69e747d4b71175e4f781082aefdd6ee54b651e73c3f05229e784a266b0d6baf. CPython 3.13.12 from Slot bash "$E/replay.sh" for adaptive159, stages exercised separately and wrapper syntax checked. Controls research/possibility/order_pairs.json. Evidence 39c2edb31b9ec12a9e1047278fec933f00da0e7694d4e363e4b26dec6aeea5de. Next remove the dependence on previous witnesses and hand-picked pivots, implement a direct certifying compiler and independent replay.
