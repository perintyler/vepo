# An identifying query suite without source-pair construction

Each path independently chooses any distinct Rust file among two donors and target in service179's nine Git triples. Empty bytes model absence. Exact transcript queries are drawn from the fixed target CLI catalog. Every path-specific lookup returns its function bag and recognized call edges in a fixed triple-wide name universe. Find the fewest fixed queries preserving every distinction the entire catalog can make between any two file mixtures. Count all such optimal suites. This is a version of [Test Cover](https://arxiv.org/pdf/1212.0117) with implicit items, multi-valued observations and indistinguishable items identified.

|Triple|Sources|Queries|Minimal constraints|Optimum|Ties|Target neighbors only|Union graph only|
|---|---:|---:|---:|---:|---:|---:|---:|
|513|70995555415693983744|480|13|12|153600|5|5|
|120|3779136|228|4|4|2|4|4|
|144|278628139008|162|7|6|10|5|5|
|168|10077696|122|5|5|8|5|5|
|192|362797056|99|5|4|6|4|4|
|216|60466176|80|2|2|1|1|1|
|240|8707129344|66|6|6|3|5|5|

Two abstentions, 021 and 604. The optimistic shortcuts can fail even where the prices tie. On 120 the lowest-mask optimal neighbor suite misses a distinction. On 513 both shortcut suites miss eight minimal constraints. Each mixes up some observable states. No semantic equivalence or independent query-cost claim.

## Why one-file edges suffice

Equal selected transcripts at x,y imply equality throughout the subproduct of their corresponding file choices. At every reached name all individual file answers agree, so induction on finite walk length preserves the trace even with cycles. Walk from x to y one file at a time. If every edge distinguished by the catalog is distinguished by the selection, then no step changes any catalog trace. Necessity is immediate. Sol independently proved this and showed failure for constraints even on a connected domain. The bit path 000,100,110,111,011 exposes bit one and conditionally bit two when bit one is zero. The first bit alone detects all changing edges while missing the distinction between the ends.

For each path and pair of versions mark names with differing local answers. In every environment the distinguishing roots are exactly those reaching a mark, since the two walks coincide up to the first mismatch. Collect nonempty root sets, discarding supersets. Hitting all remaining sets is necessary and sufficient. Branch by first chosen root of a smallest unhit set, excluding earlier choices, and add optimal tie counts across disjoint branches.

The first search bounds reverse reachability using intersection and union of remaining arcs per path. Prune when mandatory roots contain a witnessed constraint. It completed six cases, exceeding 40M reverse visits on three. The amended method solves reverse reachability via reduced ordered decision diagrams with one multi-valued digit per file. Each guarded arc contributes the conjunction of its guard with current reachability, disjoined into its predecessor to fixed point. Cofactor all root predicates together, grouping identical predicates. On 144 just 485 nonterminal nodes and 690 search states sufficed. On 021 the 400k Apply budget failed, on 604 the 100k search budget failed. Work remains exponential in general. Replayed every retained edge by concrete fixed point. Kernels agreed in all six overlaps. Both methods also matched exhaustive 71030 pairs and 2822 suites on the same 128 tiny products.

Private 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561. CPython 3.13.12 from Slot bash "$E/replay.sh" passing the four service179 cache directories. Stages exercised separately and wrapper syntax checked. Evidence 2e2e237a863c63e54314d876644420b51587c909f3066896cf783e98d9951dfb. Next avoid building irrelevant guarded reach functions by propagating stronger necessary reachability and searching only for uncovered distinction sets.
