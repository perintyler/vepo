# A jointly realizable boundary for identifying query suites

Same nine whole-file products and exact terminal spelling transcripts as detect180. The two previous abstentions are resolved. The new solver matched all seven complete previous kernels including the baseline sets. It also matched the same exhaustive 71030 tiny pairs and 2822 suites.

|Triple|Source count|Roots|Minimal constraints|Minimum probes|Optimal suites|Neighbor optimum|Union optimum|
|---|---:|---:|---:|---:|---:|---:|---:|
|021|32035263720712739136495081432339877931916158042112|777|18|18|2268|12|12|
|604|103027913975594533996940230656|466|22|20|259200|4|4|

Both shortcuts miss seven constraints on 021 and eighteen on 604 for their least masks. A constraint is a nonempty set of roots distinguishing an actual one-file edge. Hitting all minimal constraints preserves exactly all catalog distinctions across all pairs by the product argument of detect180. Every retained witness was rescored with concrete lookup edges. On 021 the 18 minimal sets are disjoint, covering 34 roots, so each requires its own probe.

## Lower set and an exact attainability test

Fix an event, the file and two versions being compared. Begin at every name whose record differs there. Keep one of the versions fixed. Before any walk reaches a difference the versions have identical outgoing edges. All other files are independent variables. Close the marked set backwards by inserting a caller if *one file in every remaining version calls into the current set*, possibly via different callees. This is a local adversarial reachability relaxation related to [game attractors](https://arxiv.org/pdf/2105.14247). A caller certified this way reaches a mark in every completion by induction.

At the fixed point collect, per file, the versions admitting an arc from outside into this lower set. If every file has a remaining version with no such arc, choose one independently per file. No outside vertex then reaches a mark, so the lower set is attained exactly. Conversely an incoming arc in any chosen file forces an outside vertex. Sol's two versions with arcs from different callers show why avoiding crossings separately per caller is insufficient.

If the attained set contains any queries, its projection dominates every other completion by inclusion. An empty projection imposes no constraint. When some file must cross, branch on its version. Otherwise in the empty case branch by first crossing file and version, restricting preceding files to noncrossing versions. The omitted all-safe completions have empty projection. Prune on a known nonempty constraint already inside the forced roots, or absence even in the union graph. Seed with each event in a target background. Hitting and counting then use detect180's first-choice decomposition. Worst case still exponential.

021 took 257 search nodes with 541903 forced propagation visits and 2146444 ordinary reverse visits including baselines. 604 took 159, 140394 and 562992 respectively. Both earlier interval searches exceeded 40M reverse visits. Ordered diagrams exceeded 400k Apply entries and 100k search nodes respectively. These are operation-specific measurements. Few probes need not mean few records accessed.

Private 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561, CPython 3.13.12. From Slot bash "$E/replay.sh" passing service179's four cache directories. Stages exercised separately, wrapper syntax checked. Evidence ac272d4508fc4f2c9f913a993cb25a2549048d3a32468858a67a43a84348e6ae. Next test whether fewer probes buy anything over exact shared lookup caching and whether the unknown variant can be reconstructed up to observations.
