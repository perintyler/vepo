# An exact minimum edit budget for a history pair

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result and scope

SearchWidth.solve takes two optional natural cost tables on one fixed finite rectangle, with a query satisfying Guarded.Correct. SearchWidth.exact proves that it returns some k iff the endpoints admit a path of equivalent intermediate tables changing at most k distinct grid cells in each step and no smaller budget works. SearchWidth.failure gives none iff the endpoints are inequivalent. The executable instance uses Guarded.localQuery. A zero answer is allowed, including identical or empty grids. This is the minimum simultaneous width. It supplies neither a witness path nor a minimum number of steps.

Atomic.Linked and Edits.Same count differences only inside the rectangle, deduplicating source and target labels. Duel.history recovers the Round 2 visible reach and pure word outcomes, including the winning rank and sum, repeated letters, absence and the separated future tests. Each state need only be an optional table, without graph realizability, a fixed missing pattern or an a priori bound on possible detours.

## Algorithm and proof

For each target generate each single-column profile with values missing or 0 through B+1, B the larger endpoint maximum on the grid with zero fallback. Hold all other columns at the source. Filter the pool through the checked substitution query. Start with the source, repeatedly add all profiles within Hamming distance k of the reached list, and discard the newly reached profiles from further consideration. Stop when nothing new can be added. Test agreement on the box with the destination projected onto just that column. Repeat budgets in increasing order up to the number of distinct inputs. Equal and inequivalent endpoints are handled directly.

Flood.invariant and complete certify the finite closure loop without requiring decidable equality of functions. Every nonterminal iteration shrinks the pending list. SearchWidth.covers and across use agreement on the grid to cover each projection of a bounded path. Capping.cutoff supplies the finite bound for any route. SearchWidth.sound gives an unrestricted route per successful projected endpoint, then Atomic.project and decompose lift it into the full product. SearchWidth.testLaw and the upper bound justify both the range and the first success.

Compare [Dijkstra's 1959 graph search](https://www.cs.cornell.edu/courses/JavaAndDS/shortestPath/1959dijkstra.pdf), problem 2. This uses elementary reachability at fixed thresholds with no edge-length optimization. The mathematical work is reducing an infinite product of history distances to finite column problems and preserving necessity under detours. Each pass can generate (B+3)^d profiles per target at d distinct inputs, plus feasibility queries. No efficiency claim. Sol's independent challenge raised occurrence identity, the zero case and full word tests. In this model repeated labels are references to the same cell, with repetitions in an observation still charged separately. The full history query and the independent type audit confirm that scope. Costs unknown.

## Controls

flood_control.py constructs a finite graph on 81 small tables with absent, zero and unit values, grouped by five direct word outcomes. It compares 17 deterministic ordered pairs against independent graph searches with duplicated grid labels in Lean. Fourteen budgets of one, one of zero and two rejections agree. Both empty dimensions return zero. The equivalent three-target moving tie takes width two. For the disposable chain, deleting the dominated old base has width one. Changing the live ancestor cost is rejected. The native evidence is the parent order and ID ranks used to construct these model variants. The finite graph exercise by itself cannot exclude larger-cost detours.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3292 from 50ca0aca14f9705ed652cfab49e77550f7b8423af05e5fb982340c3bd98cc03b to 89ea2ed6743c5c978f5c7784a08e538587c2a430413d599e86c2939f9b313d73. Sync and all 523 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 436 modules, 2,240 theorems. Dependencies overlap, propext 2,110, Classical.choice 1,913, Quot.sound 1,999, 128 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-flood/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/flood_control.py
    CHECK_CHANGED_FILES="$(vepo ls 89ea2ed6743c5c978f5c7784a08e538587c2a430413d599e86c2939f9b313d73 research/lean)" vepo check

Next recover extremal partial costs of live targets.
