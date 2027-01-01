# One additional edit can remove an unbounded number of rounds

Use ITINERARY.md with exactly two disjoint unknown transfers, each a chain of two roots. All other roots have exact old and new values. Execute up to p unit primitives per round. Across distinct primitives of a round no addressed paths may be comparable by component prefix, including equality. Thus each round has deterministic atomic behavior in any serialization. In particular two distinct children can be used in parallel. Helpers of arbitrary depth remain allowed. Work counts primitives. Time counts rounds, with communication and scheduling overhead excluded.

Let d be the shortest number of connector arcs from one chain's terminal value to the other's initial value in either order, with zero allowed. Let R be the number of roots. The entire Pareto frontier is obtained by discarding dominated rows of this table.

| construction | work | rounds |
| --- | ---: | ---: |
| shortest join, if d finite | R+1 | max(d+5, ceil((R+1)/p)) |
| independent transfers | R+2 | max(3, ceil((R+2)/p)) |

This is a discrete work and parallel time tradeoff in the spirit of [Brent's parallel evaluation](https://maths-people.anu.edu.au/~brent/pd/rpb022.pdf). Here the compiler changes the computation while preserving the entire success domain, and the stated limits are exact for every positive integer p.

## Lower bounds

By ITINERARY.md work is at least R+1, with equality possible precisely for finite d. Consider any script at equality. Among 2R first departures and final establishments, at least R−1 pairs share an operation. Set aside paired same-root overwrites. On remaining vertices the paired moves form an acyclic directed path forest with at most one path, counting isolated vertices. All four transfer roots must belong to it. With L vertices, this path forces L+1 strictly sequential operations. The last vertex departs, each predecessor moves into a vacancy, then the first vertex receives its final value. Adjacent events touch the same root, excluding a tie even in a parallel word.

Restoring any missing survivor link as in ITINERARY.md must link the end of that single path to its beginning. Break the resulting cycle at a constant link. This never introduces a new vertex. The restored path contains both chains joined by connectors, so L is at least d+4. This argument handles temporary storage and repeated constants even if a prescribed move was split.

Every script needs at least three rounds. Initially all roots are occupied. A surviving value cannot move directly to its destination in the first round. It must begin moving in that round to finish in two. Its only available first destination lies strictly beneath its own source, since no outside helper is legal and all other roots are occupied. The next round would have to move it from that descendant and also install the final constant at the parent. Those actions conflict. The capacity lower bound is immediate. For work at least R+2 both lower bounds are attained together at R+2.

## Attainment

Choose a shortest joining trail by two breadth-first searches or use two separate trails. Their expanded scripts are disjoint serial chains, with one independent overwrite for every unused connector. For chains of lengths l_i and total work W, take h equal to the larger of the longest chain and ceil(W/p). Allocate consecutive positions in a cyclic list of h rounds to each chain, continuing the cursor between chains. Sort each chain's assigned rounds and place its operations in order. No chain repeats a round, and each round receives at most p operations. This proves the bounds and constructs schedules.

## Checks

Run python3.13 -B -m unittest test_rounds. Across 11,300 finite-lane cases on tiny multigraphs, enumeration of acyclic first/last matches with path lengths and the three-round floor agreed with the returned frontier. Reversing every layer also recompiled exactly. In 5,827 cases both choices survived. This checks a separate lower bound computation and the witnesses. The three-round floor is proved above.

On the ITINERARY.md workload of 1,317 connectors from typed Git transitions at d6036f206787580a4b0f6d8548b43e1579589ecf, the forward gap for crates/vepo-cli/src/main.rs gave d=119. With eight lanes 1,322 edits took 166 rounds and more work could not improve it. At 16 lanes the two alternatives took 124 and 83 rounds respectively. At 512 they took 124 and 3 rounds. The reverse gap required 1,323 edits at every width. All four files, both directions and six lane counts were compiled. These are logical schedules for constructed tasks, with no native speedup claim.

Sat Dec 19 21:04:54 UTC 2026 parent 6c008842749a91bc561cdaea8c7e3ab914a8f580835c9bcc93beb5edbadd02b9 new cbf7560b63aa05591734e56c4fbdbca6e4c767ce373af3117455aca6933e32f8 op 3381. Clean CLI MCP 2bb27f6. Verified 409 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 428 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol rounds_review confirmed both candidates. Next universal bounded parallel depth.

Evidence manifest SHA-256 50a728eabb6632aa026536556bea1eb508b5807a41f574822cd36f7bdc109693.
