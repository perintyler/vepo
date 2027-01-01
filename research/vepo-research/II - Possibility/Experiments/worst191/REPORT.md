# Exact worst cache tag over all source states and workloads

Same lexical state family and freely chosen CLI workloads as conditional190. For a specified workload, one code per future-equivalence class inside the current answer suffices. Tags may be renumbered independently at each answer and workload. Take the maximum number of values required over all current states and workloads. The larger endpoint value matched a certified global upper bound on every one of sixteen real pairs. Thus the worst endpoint widths reported in conditional190 are also exact global widths. The prediction of an interior increase fails on these inputs.

|Pair|Legal states|Queries|Maximum values|Bits|Universal shared bits|
|---|---:|---:|---:|---:|---:|
|021|29201850157265588224|840|241591910400|38|39|
|150|1572864|143|192|8|12|
|240|3870720|71|128|7|10|
|513|1241514528|583|65552|17|17|
|604|154618822720|615|12582912|24|28|

For 513 the largest singleton maximum is 65536, so combining requests can increase even the bit width. These are widths beyond an already cached answer with known workload, not total message sizes.

## Eliminating the source

At a fixed source, conditional190 used K(p) for the queries forcing bit p in their present answer. The queries seeing every legal p-edge are contained in K(p) at every source by interval connectivity. Replacing K by these universal requirements gives an upper bound, which ignores whether unforced choices are jointly attainable. Maximize the number of ideals of the possible residual essential groups using the same [conflict-set branching principle](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf). For 021 this upper bound used 15 subset states, 7635 safe-set terms and 66 distinct induced counts, after visibility discovery. A preliminary cardinality-only bound gave 44 bits, six more than required. For 604 these counts were 114, 14427 and 56. The lower witnesses come from separately validated endpoint optimization. Exact numbers and operations are in second.log.

For a possible gap use a stronger search. A desired free essential set S must fit inside an answer interval. Its order-convex hull H lies in the interval difference. As Sol verified, one can choose smaller witness endpoints differing exactly on H by adding to the lower endpoint all prerequisites outside H, then adding H. Force those prerequisites on and strict successors outside H off. Seek common settings of unrelated coordinates. Every root avoiding all differing records on H is safe. The endpoints agree on that whole batch. Check whether these roots collectively see some edge somewhere for each group in S. Conversely any feasible batch is contained among the safe roots of such a witness. Use necessary reverse reachability to prune and branch on a path crossing its boundary. All real bounds matched before this fallback. It recovered exact maxima on 38568 tiny source-batch points in 128 systems.

A strict interior example has groups a before b, and independent p. A root calls a leaf if a is absent or b present. Only p changes the leaf. At both endpoints the query sees everything. When a alone is present the same answer allows either p, which becomes visible after importing b. Implemented maximum two versus one. Thus empirical endpoint tightness does not justify assuming it elsewhere.

Private 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561, order_pairs.json pins. CPython 3.13.12 from Slot bash "$E/replay.sh" with obligations11, search14, history118, transfer139 caches. Stages exercised separately and wrapper syntax checked. Evidence de2d9980f4bbce174575fca34d09da1cb2a51d57b05e2f150767b2b7af6d90ab. Next compile a reusable state navigator from the two endpoints, supporting arbitrary answers and edits.
