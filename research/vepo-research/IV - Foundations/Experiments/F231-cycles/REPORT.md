# A directed constraint graph for verification work

Use F229's prerequisite order on one-time changes. After reusing any justified receipts, suppose the remaining obligations are feasible patterns (A_i,B_i) requiring A_i present and B_i absent. An ideal is one reachable state. Assume all local tests can run there together. For every i draw i→j if B_i meets ↓A_j. Feasibility excludes loops. An arc forces i strictly before j on any history witnessing both.

## Exact compilation

* One state suffices for a set of obligations iff it contains no arc. The union of the positive downsets is then a witness.
* One history suffices iff the induced digraph has no directed cycle. In any topological ordering insert the positive downsets cumulatively. No earlier demand has forced the inclusion of any forbidden element of the current one. Taking successive set differences in prerequisite order realizes the nested ideals.
* With one history, the minimum number of inspected states for a nonempty acyclic set equals the maximum number of vertices on a directed path. Assign each vertex to its longest ending path length. All arcs go to strictly later levels, so each level is served by one cumulative state. A path forces that many distinct states.

Thus minimum direct probes equal the chromatic number of the underlying simple graph. Minimum histories equal the dichromatic number, the least number of acyclic classes. For R histories the minimum total inspected states equals the least sum of longest path lengths over partitions into at most R acyclic classes. A state shared by several histories may be assigned to one of them along with every obligation it witnesses. Probe counts need no double charge. The construction works for partial receipts, arbitrary overlapping scopes and arbitrary prerequisite depth.

The single-pair cycle criterion is the classical [alternating-cycle characterization of reversibility](https://trotter.math.gatech.edu/papers/148-Graph_of_critical_pairs.pdf) of Trotter and Moore. Here obligations can require whole sets, and the nested ideal construction keeps the number of actually probed states visible. Treating pairwise compatibility as sufficient for one history already fails on a directed triangle. Acyclicity is exact even for larger scopes.

## Realization and hardness

Every loop-free digraph G occurs on disjoint two-change scopes of a poset of height at most two. Give vertex i two changes a_i and b_i with relations a_i<b_j precisely for i→j. Require b_i included with a_i absent. These obligations give exactly G.

Even if every local pattern of each such pair is required, the minimum history count is max(2,dichromatic number) for nonempty G. Within an acyclic class S, insert all outside a's first and all outside b's last. Among selected pairs arrange b_i before a_i in a topological order of their vertices, respecting every cross constraint. This reverses exactly S. With at least two nonempty classes each pair receives both orders. For a single class add the history with all minima first. Initial and terminal states supply the two constant patterns.

For symmetric arcs this is ordinary graph coloring, implying NP-hardness already for complete coverage on the listed disjoint pairs. Sol color231 independently proved this symmetric case. There is no promise that a sparse family of verification scopes makes optimal integration tractable. The hard prerequisite relation can itself encode all conflicts.

## Paging correspondence

Suppose the obligation digraph is acyclic, with a proper q-coloring. Read the colors in any topological order as a word. An offline paging plan on R initially empty slots gives an assignment to R histories, one per slot. Give each request to the slot holding its color, loading on a miss. Each slot's successive runs are groups of same-colored vertices, hence arc-free, and all arcs within the slot respect run order. A single cumulative state per run is enough. Thus optimal paging misses upper bound inspected states for this given ordering and coloring.

Conversely for any word draw an arc from each earlier position to every later position with a different symbol. Such a digraph is realizable by the construction above. In any history, sorting its assigned positions by word order gives runs of equal symbols. Consecutive runs force strictly increasing probe states, and a path can take one vertex per run. Conversely the levels by run number suffice. Minimizing total runs over assignments to R slots gives offline paging exactly. To see why duplicate symbols in different slots cannot help, maintain a true cache containing the distinct last symbols of all nonempty assignment slots. When one changes, at most one new symbol needs loading. Evict only an unneeded one if full. The converse uses the physical slots of a paging policy. This is an equivalence on worst instances even if probe order across different histories is unconstrained.

This abstract cache has freely chosen eviction and identical pages. The Director's 20261219-r17-tree-buffer-history report documents a different native cache where prior reads and failures affect future retention even at equal leaf observations. The analogy above makes no native admission or eviction assumption.

## Evidence

Python 3.13 -B enumerate.py enumerates all digraphs through four vertices up to isomorphism, with 218 classes at size four. Independent ideal enumeration and prefix-path propagation agree with the two criteria for every reversal subset. word.py compares slot assignment and offline paging on all restricted-growth words with no adjacent repetition through length eight and alphabet at most four, for every meaningful slot count. Structural counts 24972+2066 excluding local loops. Inference unknown.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 9510abc215b1bc4ba3169a603928ac318b9784abe0ebf912e024420cf767921f. No absolute novelty claim.

Next derive the sharp worst paging word and its resulting finite capacity law. Then compile plans with independently checkable witnesses for saved source inputs.
