# Sharp temporary-edit bounds for two-file navigation

    python3.13 -B research/possibility/optimal_detour.py
    python3.13 -B research/possibility/optimal_detour.py --ranks 0 1000000000000 --moves

Run from the repository root with the pinned Vepo projections available. The default run checks the proofs and exercises all three policies. Switch IDs, trace format and family are defined in DETOUR.md. No solver or prebuilt model index is required. This verifier supersedes the earlier fourteen-switch upper bound.

## Two different optima

A temporary switch agrees at the endpoints but changes during the route. Count distinct switches. A move can change many switches simultaneously provided their union of affected files has size at most two. In the staged lexical family, the smallest fixed list of permitted temporary switches covering every pair has size **11**. The worst pair needs **7**, and this same list achieves that guarantee. Each differing switch changes exactly once in the construction. Lower bounds hold even allowing extra reversals. These optima concern the full staged family. Indexed maps are a subset, so they inherit the upper bounds.

## Upper certificate

The three plans differ only in which overwrites they omit.

|Policy|Common initial value required|Skip switches|Generated and suggested groups|Proof literal reads|
|---|---|---|---:|---:|
|0|Any|None|50|1319225|
|1|122 off|1247 and 1240|52|1363175|
|2|1247 on|1599|33|315681|

Propagate the common initial requirement in the quotient. Freeze all derived values outside the plan, reducing clauses by those values only. The initial requirement itself can later change. Check that each remaining clause touched by the plan is satisfied by its first touching group. These sequential [autarkies](https://arxiv.org/abs/1505.02371) send both endpoints to models agreeing on the plan. On untouched clauses rediscover the direct two-file splice proof from the entire remaining variable set. Restore the second endpoint by undoing its preparation. Only helpers initially opposite the prescribed value at both ends are temporary.

Unit propagation in parallel over the 2048 helper assignments leaves 432 candidates including every feasible pattern. Examine the intersections of all ordered pairs of mismatch masks and choose a cheapest applicable plan. The largest cap is seven. No premise about independence of the eleven bits is required. The 28740 pattern literal reads and 81430 scalar unit reads are separate from the three splice proofs, extraction, packing and replay. The default results include a necessary seven-switch case using 12 batches. This optimizes the worst temporary count, with no shortest-path claim.

## Lower certificate

The five pairs in obstructions.json are masks over original switches. Bit i denotes switch i. Every mask must be feasible, constant inside each equivalence class and exactly recoverable from the lifted quotient. Equivalence means every valid intermediate also moves a whole class at once.

For a binary implication u implies v whose classes together span more than two files, a transition from 00 to 11 visits 01. A direct jump exceeds capacity and 10 violates the implication. Any common value forced opposite by unit propagation at 01 must change temporarily. Across the witnesses nine distinct representatives are forced.

The final pair also exhibits two cycles. Each edge uses a clause containing negative source and positive destination. All remaining literals in the chosen clause are false at both endpoints. If they stay false the cycle coordinates must all agree, which precludes switching the cycle at this width. Each cycle forces a temporary change from its outside variables. Their two pools are disjoint from one another and from all nine forced representatives. The final pair alone forces five individual choices plus the two pools. Across all pairs the fixed list needs nine plus two. The upper certificate meets both bounds.

This is a labeled [reconfiguration](https://arxiv.org/abs/1404.3801) result over injective byte projections. Spelling collisions, parse limitations and missing binding information restrict the observation. No build or behavior guarantee follows.
