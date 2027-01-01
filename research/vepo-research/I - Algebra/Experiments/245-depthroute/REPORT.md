# An ancestry route with less parallel depth

Keep ANCESTRAL's input and observer. Require exactly a specified touched set T. Preserve route order on each file and treat every chosen edge as one atomic job even for empty changes. Minimize the Pareto pair of total file edits and critical path in jobs. Two incomparable jobs touch disjoint coordinates, so their guarded transactions commute. This remains a flat, prefix-incomparable model.

## Max-plus scheduling state

Discard edges touching anything outside T. Sweep backwards to remove vertices unable to reach the target and compute which file names may and must be touched by a suffix. At each vertex the may set is the union of the outgoing edges' touched sets combined with their child may sets. The must set takes the intersection of each edge's touched set union its child's must set. Also compute which edge IDs are reachable. Drop histories missing a required name outside the may set. Erase missing obligations inside the must set. On taking an edge, previously erased obligations are either met on that edge or still mandatory at the child.

For a fixed route prefix let r(f) be the last finish rank of a job touching file f, or zero initially. Any next job finishes at one plus the largest such rank on its footprint, with empty maximum zero. This is a [max-plus synchronization recurrence](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3). Instead of keeping all r, store for each possible future edge e the maximum r on its footprint. If a job finishes at time t, raise every overlapping edge value to at least t. This is exact since all ranks on touched files increase to t and all others are unchanged. Discard edges unreachable after the step. The implementation encodes each positive threshold by the bit mask of edges meeting it.

At a common vertex discard a prefix if another has a subset of its remaining obligations, no greater edit count or current height, and componentwise no larger future profile. Every suffix accepted by the discarded prefix is accepted by the other. Profile updates and height are monotone for any common continuation. At the destination only height and cost remain, so the algorithm returns one witness for every nondominated pair. It does not minimize transaction count at ties. The worst case remains exponential and the implementation signals overflow.

## Evidence

Run python3.13 -B -m unittest test_depthroute. Enumerated all two-file edge masks on complete forward graphs through three vertices after the origin and all requested supports. Added 600 random graphs on five, eight and twelve vertices with seed 245. Compared 18,992 queries to a literal path oracle examining 58,010 paths and reconstructing every overlapping-job dependence. Every Pareto set and returned witness agreed. Twenty-four queries had multiple frontier points.

For d6036f206787580a4b0f6d8548b43e1579589ecf solve over all 575 ancestry edges. The first-parent support is required. The algorithm used 4,755 transitions, a dominance comparison allowance charge of 108,290 and at most 64 retained states at one vertex. Both frontier witnesses replayed by independent per-file predecessor construction and parallel layers, giving exactly the first-parent guarded transaction and the pinned target tree.

| route | edits | height | transactions in witness |
| --- | ---: | ---: | ---: |
| first parent | 1756 | 164 | 249 |
| minimum edits then height | 1476 | 130 | 187 |
| minimum height then edits | 1492 | 128 | 191 |

ANCESTRAL found an equally cheap 186-job path also of height 130. The difference illustrates tie selection. Sixteen additional edits buy a reduction of two critical-path jobs. A large merge job costs one unit here even if it touches many files. A weighted replay can test whether the benefit survives charging individual operations.

Sun Dec 20 02:03:41 UTC 2026 parent 87a6f08c05c8d8324b799b1d5d23bec37905a9c02e6dfd5d58dd4f18f6ddd9b8 new 2c5aa06ef1e0a944ef72a4de6a4eb14aee34f29437657e5cfe25eb8c42d8b265 op 3521. Clean CLI MCP 2bb27f6. Verified 658 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 681 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol depthroute_review supplied future-edge maxima and missing subset dominance. Next use actual lookup and update operation counts.

Evidence manifest SHA-256 a5fd265cbc0fc19fc15fff2da30846da421578cd28e07f249181d45d468076aa.
