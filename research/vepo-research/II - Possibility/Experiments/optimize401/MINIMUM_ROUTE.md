# Proving a minimum number of temporary edits for a pair

    python3.13 -B research/possibility/minimum_route.py
    python3.13 -B research/possibility/minimum_route.py --ranks 0 1000000000000 --moves

Run at the repository root with the two native projections described in DETOUR.md. The default cases are the seven domain witnesses, five worst-case witnesses and an additional pair with an unavailable guard. The rank arguments use the original source ordinal. Intermediate states may use the full staged family. No external solver is needed.

A step edits at most two files. Pay one for each distinct original switch that agrees at both ends and changes along the way. The optimizer reports `optimal` only when a proved lower bound matches a fully replayed route. An `unresolved` result means that the midpoint search failed or a resource cap intervened. A reported lower bound still applies. With `--moves`, switch IDs refer to the full original staged representation. The objective permits repeated flips, and does not measure batches, payload or developer effort.

## Lower certificate

Every reported pool has two lists, a representative support and a set of agreeing representatives. The support differs throughout between endpoints and spans more than two files. A legal path must therefore visit a mixed assignment on the support. For each such assignment the verifier fixes the pool to its common endpoint values and replays unit propagation on the quotient. A contradiction for every assignment proves that at least one member of the pool changes temporarily.

Discovery uses a separate indexed propagator. A decision about a mixed assignment has an empty reason. A frozen value has a singleton reason. An implied value inherits the union of the reasons that falsify the other literals. Combine reasons for every literal in a refuted clause, then take the union across mixed assignments. Remove that entire pool from future assumptions. The verifier checks disjointness of pools and of underlying raw groups. Each pool contributes the smallest original class size among its members. The estimate can be weak if different explanations overlap.

## Upper certificate

The domain proof in ROUTING_DOMAINS.md gives a direct move sequence whenever the endpoint difference contains none of seven forbidden supports. To match the lower bound with two direct segments, look for one intermediate model. Freeze agreements outside the cheapest members of the pools. Reverse exactly one cheapest member per pool. For each forbidden support the midpoint must match each endpoint somewhere on that support, possibly at different positions.

After unit closure, complete free coordinates from the final model. If this violates a clause, branch both ways on an unassigned literal of a short violated clause. Stop after 50000 nodes or the work limit. On success, synthesize both segments, expand the representatives and replay every step against the staged clauses, file labels and emitted bytes. Check the exact temporary set against the count. Output includes the step trace digest.

A route can require more than two certified segments even when no temporary switch is necessary. The seven-model regression in test_minimum_route.py covers this case. Validity means the pinned lexical observation holds. No compilation or behavioral guarantee follows.
