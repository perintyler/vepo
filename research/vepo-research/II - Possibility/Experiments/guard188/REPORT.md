# At most two extra queries suffice for every workload on each pair

For each lexical product of future186 choose a fixed set S of extra CLI queries. For every batch B, including empty, require equality on B union S to persist after all common imports and resets. Across the sixteen products, two require two extra queries, twelve require one, two need none. These are per-pair sets and exact minima. Greedy also attained the sizes. Examples minimizing first cardinality then number of additional essential groups and endpoint lookup count follow.

|Pair|Conditional groups|Extra queries|Optima|Further groups|Target reached / full|
|---|---:|---|---:|---:|---:|
|021|46|fixture, run_lease_daemon|3|0|1387 / 1802|
|120|6|default|17|0|130 / 583|
|150|13|serve_stdio|1|8|219 / 298|
|168|3|default|9|0|7 / 239|
|240|10|run_cmd, run_in_virtual_checkout|6|4|79 / 131|
|604|28|exec|10|1|247 / 1237|

## A criterion over all subsets

Call a group conditional when some query distinguishes some but not every legal edge for that group. A set S works exactly when it hits the distinguishing queries of every edge for each conditional group. If S misses such an edge, stability with the empty batch forces S to miss all edges for that group by the common-edit argument of future186. Add a singleton conditional query. Move an edge it misses to one it sees, contradicting stability. Conversely if two sources agree on the augmented batch, join them through their intersection inside the same observation box. Each step flips an undetected bit, which cannot be conditional. Every requested query must be insensitive on all edges for that bit. Common actions collapse the step or preserve this edge type, proving stability.

This is [test cover](https://arxiv.org/abs/1212.0117) on a restricted set of state pairs. Hitting the two extreme contexts per conditional group is necessary. Picking at least one always-distinguishing query per such group suffices. The full family of feasible augmentations lies between these two families. In all sixteen cases the two computations agree on minimum size and count, proving equality of their optimal sets. The bounds need not be exact in general. Directly checked all 2658 batch stability values on 128 random tiny systems, classifying all fixed augmentations by exhaustive supersets. In 49 cases no solution exists. Sol notes that infinite posets permit nonlocal dependence invisible to any finite word. The proof uses finite ideals.

The target lookup counts show why a small number of extra names need not be cheap. No deployment or Rust behavior guarantee. Next minimize the stored information needed to stabilize results without executing additional queries.

Private 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561. Same sixteen order_pairs.json controls. CPython 3.13.12 from Slot bash "$E/replay.sh" with obligations11, search14, history118 and transfer139 caches. Stages exercised separately, wrapper syntax checked. Evidence cc3985712775f383ec069bd8eb8e48d49edef2440236eaab2a7a63faaf0721f9.
