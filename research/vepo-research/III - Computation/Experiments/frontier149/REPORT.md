# The exact price of a common dependency order

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. A finite family of demanded paths lists independent gates in evaluation order. A query returns the first failed vertex's identity and its arbitrary payload, or a successful terminal record. Model a shared terminal as an always-stopping vertex with independently required payload. An ending with already-known record may be free. Order-specific projections must be deterministic and valid. Every gate assignment is possible and observations are stable. One query selects one of the demanded paths. Reconstruct all demanded answers.

This uses [cascaded group testing](https://homepages.iitb.ac.in/~niranj/papers/Cascaded_group_testing.pdf) feedback with a restricted test menu and a different objective. Hidden failures that cannot affect any demanded answer need never be found. Define W as the maximum number of distinct visible stopping vertices in a single assignment. One query supplies only one such payload, so W is a lower bound even for clairvoyant choices given statuses alone.

## Common-order theorem

If all paths respect a common strict vertex order, the deterministic minimax query count is W. Erase known passes, truncate at known stops and make those endings free. While any unknown is still reachable on some path, choose a path containing a globally greatest such unknown v. If the response reveals a new stop x, add x to the stops from a maximizing residual assignment. Newly exposed passes have the observed values. No path witnessing a residual unknown stop traverses x before it, since those paths were truncated. The chosen query witnesses x. Thus residual W dropped by at least one.

If the response reaches a free ending, set v failed instead. The chosen path witnesses it, and no surviving unknown stop can have v earlier in its witness because v was globally greatest. The same drop follows. This proof agrees with Sol's independent argument. No assignment search is required. For explicit paths with L total incidences, process occurrences in reverse topological order. Keep a cutoff per path, initially at its end. Skip vertices known or beyond the cutoff. A new failure shortens every affected cutoff via the vertex's incidence list. Each selected occurrence becomes known or inaccessible. Prefix observations can be updated by scanning the path, or by maintaining links over still-unknown positions, deleting all occurrences once when learned. With dense integer ranks and a vertex index for returned failures the latter costs O(L) bookkeeping plus the actual queries and output expansion. No guarantee of low latency or cheap processing of explicitly exponential path collections follows.

For arbitrary path orders with at most two optional gates per path equality still holds. Handle unknown terminals first (any response identifies a new stop). In the free-ended residual, choose a gate that occurs but never first if one exists. It must be last in every occurrence, so failing it in the free-ending proof cannot obscure a remaining witness. Otherwise every remaining gate is first somewhere and all can fail simultaneously. This proves the sharp depth boundary below. Another sufficient condition from Sol is at most one more unresolved path than W.

## Three gates with conflicting order

Use seven private gates a_i and seven shared gates t_i. Paths are (a_i,t_i,t_j) for each j−i in {1,2,4} modulo seven. This uses the seven-point [doubly regular tournament](https://doi.org/10.1016/0097-3165(72)90098-2). First take free endings. Let S index pairs (a_i,t_i) that both pass. Outside S each row supplies at most one initial stop. Extra stops reached in the third position are t_j outside S. A t_j already counted as the initial stop of row j cannot add to the count. With C_i={i,i+1,i+2,i+4}, the total is bounded by

    7 + |union of C_i for i in S| − 2|S|.

Indeed at most |union C_i|−|S| distinct terminal t stops are possible and at most 7−|S| initial stops. Any two distinct C_i intersect in two elements by direct differences. Thus the maximum is nine, attained for any chosen pair S by failing a and t outside it. Whatever the first query (a_i,t_i,t_j), take S={i,j}. It learns no failed payload yet nine distinct stops remain necessary. Ten suffice. Start with seven queries j=i+1. They identify t on S and S+1. At most three needed t statuses remain. For |S|=1 the residual is ≤2, for |S|=2 the union has size six and S∪(S+1) has size at least three. For |S|≥3 at least four vertices are covered. Query any exposing path for each remaining required t.

For h disjoint copies sharing one initially unknown terminal record, W=9h+1 but the worst cost is 10h. Against a deterministic adaptive policy choose the indicated pair in each copy when it is first visited. Each first query returns the common terminal, and nine failures per copy still require their own queries. The seven-plus-three construction learns that terminal whenever visible. This gives an unbounded additive gap with exactly three optional gates and otherwise independent payloads. It does not imply an unbounded ratio.

## Evidence

Python 3.13.12. Run nice -n 15 python3.13 -B test.py, paley.py and game.py separately. Seed 149 random search (2997945 path checks) missed the obstruction. The design check used 344064 path evaluations across all 16384 masks and verified all 21 possible first-query witnesses. The independent game recursion checked 1040 common-order or depth-two instances with 3886 states and 117315 charged choices. It also verified the final repair bound over 128 active sets. The common-order potential and the seven-point gap are compact Lean targets.

Next test compressed path families directly on native Vepo storage. Repeated subtrees can encode exponentially many path names with few distinct underlying dependencies.
Evidence manifest SHA-256 84e424fe79fd6250481ea55b2e7f5ff4f4ae9dec54afacdd5041e1322bcc1843.
