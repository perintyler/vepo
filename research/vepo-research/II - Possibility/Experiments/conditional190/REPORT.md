# Tags conditioned on the cached answer

Fix the legal family and a workload B. Let its current observed answer be t. The tag may now depend on B and t. Under the same future186 actions, the minimum alphabet size at t equals the number of distinct projections onto B's essential groups among sources with answer t. Two projections are distinguishable by a future action word, and each projection suffices by future186. Different answers can reuse the same tag values. Compare [zero-error coding with side information](https://ieeexplore.ieee.org/document/1055607/) with the answer available on both sides. This is a state cost excluding the shared source model and cached answer.

The transcript class is an interval of ideals. Remove all forced coordinates by closing required ones downward and required zeros upward. The exact number of tags is the number of ideals on the induced order of remaining essential groups, since every such ideal extends inside the interval. This set of groups is contained in the batch's conditional groups. Count by component decomposition and branching on whether a central element belongs, removing prerequisites if present or successors if absent.

## Optimize over all batches at a source

For group p, E(p) are queries that can ever see its change. K(p) are queries whose current answer forces its value, including prerequisite propagation. Batch B contributes p to the residual iff it meets E(p) and avoids K(p). Intersection of current answer intervals takes union of their fixed bits. A desired set S of residual bits can therefore be obtained or exceeded iff the batch of all names outside the union of K(p) over S intersects every E(p) over S. This is Sol's interval elimination specialized to groups. On failure shrink an infeasible subset and branch by removing each of its members. Memoize by remaining set. Adding a residual group strictly increases the ideal count, so feasible candidates need no subsearch.

|Pair|Shared bits tag189|Worst batch on old|Worst batch on new|Unresolved singleton maxima|
|---|---:|---:|---:|---:|
|021|39|38|0|604|
|126|3|3|1|0|
|150|12|8|1|2|
|240|10|7|0|0|
|513|17|17|0|1|
|604|28|24|0|0|
|615|25|21|0|0|

Nine of sixteen lose width relative to shared tags even at the worse endpoint. Across all sixteen, only 126 and 150 have a nonzero requirement at the newer endpoint. Here we count side information needed while the current answer is known, without granting the decoder prior knowledge that the actual source is an endpoint. On 021 the 38 bits encode up to 241591910400 possible futures. For each individual query compare the worse endpoint to an upper bound using all its conditional bits. Exact alphabet bounds met in 4138 of 4749 queries. Matching the maximum of singleton upper bounds somewhere on each pair does not settle each query. All 10672 tiny endpoint-batch cases across 128 systems matched explicit fiber projections and optimum.

Private 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561, all order_pairs.json inputs. CPython 3.13.12 from Slot bash "$E/replay.sh" with obligations11, search14, history118, transfer139 caches. Stages exercised separately, wrapper syntax checked. Evidence f04c636cd667f3d5a1ba059ca7f647c45fdb1a3267aa51826348b496d7db25b4. Next optimize over every ideal and every workload jointly.
