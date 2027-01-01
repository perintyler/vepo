# Direct routes between indexed Rust projections

From a Slot run

    python3.13 -B research/possibility/direct_route.py --pair 0 1000000000000

See SOURCE_ORDINAL.md and WAYPOINT.md for the model and prerequisites. Use `routes = Routes(atlas)` and `engine = Direct(routes)`. For representative sets from `routes.target(k)`, use `moves = engine.between(start, end)` and iterate `routes.patches(start, moves)`. These are logical atomic batches. Nothing is applied to the checkout.

Every pair of the indexed lexical source maps can be joined by changing only differing switches, each once, with at most eight files per batch. The donors force eight. This bound concerns the peak. Length optimization is heuristic, except when a lower bound is met. The default also routes through the separate hard waypoint in 38 batches, meeting its two-sided capacity bound. There is no universal claim of 38 batches. Intermediate maps may fail to compile or behave differently.

## Certifying the step library

Suppose two legal endpoints X and Y differ on more than eight files and no allowed move copying one endpoint's bits to the other succeeds in either direction. Test every singleton. If its bit differs, changing it at either endpoint must falsify a clause that has only this one true literal there. Some other differing bit satisfies that clause at the opposite endpoint. Thus a differing variable needs both polarities in clauses sharing its active set with another differing variable. Repeatedly remove variables without that support. Previously removed bits must agree.

For each tested group touching at most eight files and containing a difference, there is still a difference outside the group. Require both hybrids to fail. Encode endpoint values separately on possible differences and identify them elsewhere. A difference flag is their exclusive or. To fail, some crossing clause must be false on the hybrid. Each endpoint has a true literal on its replaced side, necessarily on a differing coordinate. Use these consequences to strengthen unit propagation. The proof needs only necessary conditions for a stuck pair.

For each possible differing bit assume it rises. Exchanging endpoints covers falls. Bit positions in an integer track all these assumptions in parallel. Under each assumption infer a literal if all others in its clause are false. Reject assumptions with a contradiction or at most eight still possible labels. Rebuild on survivors. Also propose groups of bits forced to differ together whenever they fit. The proof is for the final tested library. Any pair stuck on that library would also be stuck on every earlier test. Thus the generation heuristic does not compromise the exclusion. In this instance six rounds eliminate all candidates using 124 added groups. No external solver or supplied search trace is needed. A residual set wider than eight with no progress causes an explicit failure.

## Constructing a route

Ignore clauses with a true agreement literal. In each remaining clause the initially true coordinates form A and the finally true coordinates form B. A left move T fails this clause exactly if it contains A and misses B. Use bit masks to test all groups and singletons, with additional whole-file moves when they fit. Swap A and B for right moves. Record a successful move on its side, remove its coordinates from the differences and retire clauses made permanently true. A used group cannot move any more bits. Because the proof applies to every remaining pair, this terminates in at most the number of differing representatives. Reverse the right moves when assembling the two halves.

The planner first tries one dependency edge per clause and packs file groups. If that meets the changed-file and capacity lower bounds it returns the checked result. Otherwise compare feasible plans including the certified splice route. Optional packing contracts ties only if all resulting strongly connected components fit. Recheck the final route on every original clause after expanding representatives. The latest initial witness must switch no earlier than the earliest final witness. Equality is safe in an atomic batch. Check disjointness, coverage and file costs again on that expansion. The CLI additionally compares incremental bytes with full rendering at each stop, bounded to 500 MiB of cumulative map data per replay.

This is a file-labeled variant of [well-graded set families](https://arxiv.org/abs/0704.2919) and [Boolean solution reconfiguration](https://arxiv.org/abs/1404.3801). The six-round result depends on the pinned clauses. A gated implication cycle can force arbitrarily many simultaneous changes when the gate is fixed on.
