# Shared frontier audit

**Verdict** — The supplied `frontier.py` satisfies the graph contract for valid inputs in `shared/SPEC.md`.

The executable `audit.py` uses only the standard library and locates the audited module relative to the script. Runs under Python 3.11.15 and 3.14.7 each checked 406 cases and 24,478 complete assignments against independent truth-table evaluation. Directed cases cover zero bits, absent factors, mixed and repeated constants, unsorted and scattered scopes, and repeated scopes with identical and differing tables. The 400 randomized cases have 0–8 bits and include constants, arbitrary scope orders, and duplicate factors.

The large case has 128 bits, 512 factors, and maximum frontier width 5. The audit checked the label and destination of each edge against a representative prefix and independently derived cut sets. The graph has 7,934 edges under the 8,192-edge bound. It checked tuple structure, distinct choices at each source, source and destination consistency, the vertex count and projection at every cut, and input preservation.

## Proof

For cut `i` immediately before processing bit `i`, let `S_i` be the processed bits that occur in a factor with at least one unprocessed bit. For any processed bit `b`, this is equivalent to `last[b] >= i`, where `last[b]` is the greatest closing index among factors containing `b`, or `b` if no factor contains it. The input pass groups each nonempty factor at its greatest index and computes exactly these last occurrences.

At cut 0 the only state is 0, the empty projection. At bit `i`, inserting the current bit and removing the bits whose last occurrence is `i` makes `keep` exactly the mask of `S_(i+1)`. Each source ID represents its prefix projected onto `S_i`. Both choices extend that projection, and masking by `keep` gives the next projection. Induction shows every full prefix follows a unique graph prefix to its projection. Every assignment to the cut bits extends to some full prefix, so every possible projection occurs and the state count at cut `i` is exactly `2^|S_i|`.

For a factor closing at bit `i`, every scope bit below `i` is in `S_i` because the factor still includes bit `i`. The edge mask therefore contains all values needed to index its table in the declared scope order. Each factor contributes to exactly one edge label or to the initial maximum if its scope is empty. The resulting maximum along a complete path equals the assignment's global verdict.

Each source emits exactly one edge for each choice, even when both choices share a destination. From any cut vertex every suffix choice sequence can therefore be followed uniquely. Every complete path recovers its assignment from its edge choices. The first and final cut sets are empty, making vertex 0 the only vertex on those cuts, including when `n = 0`. All externally returned graph containers are tuples.

If the maximum cut width is `f`, the graph has exactly the sum of `2^(|S_i|+1)` over the `n` source cuts. This is bounded by `n * 2^(f+1)` and gives the required `O(n * 2^f)` edge count.

Audited `frontier.py` SHA-256 is `53cf3b4369c6c51723b3fc764621fbb709c7c95033ccc2318202d48213470523`.
