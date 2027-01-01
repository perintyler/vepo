# Recovering concurrency at fixed foreign covers

Fix a poset P, owners, extension L and its RECHAIN closure R with surviving foreign covers F. Find a refinement Q by same-owner edges between P and R with foreign covers exactly F. Minimize height, then newly ordered pairs. R is a feasible incumbent. The result retains the original communication price of R on **every** extension of Q. Indeed any extension of Q has a chain closure inside its own order, potentially different from R, so the lower bound deserves care.

For the specific extension L, RECHAIN forces |F| changes. On every extension each original Q cover from a remote team can be reported upon its source completion. This costs at most |F| directed changes in total. Moreover two such Q covers from the same source to the same team are impossible, since they both survive in R. Reporting exactly those direct grants therefore achieves exactly |F| on every run. The worst-case optimum on Q is |F|. A cheaper protocol on individual other extensions is not excluded.

## Routing lemma

In a feasible solution route every foreign P cover along a saturated Q chain. Every change of owner uses an F edge. Replace each maximal same-owner section by its endpoint comparison. Together with the local P covers and F the routes still imply P, are contained in Q and have no other foreign generating edges. F remains a set of covers because it survives in R. Thus all inclusion-minimal solutions can be obtained by routing. This resembles [directed Steiner forest](https://theory.epfl.ch/moranfe/Publications/Journals/Journal%20of%20Computer%20and%20System%20Sciences%202012.pdf) with cost on the resulting order and critical path instead of just chosen edges.

## Exact cut search

Maintain P closed under selected local comparisons. Adding local edges cannot create new foreign covers. For an unwanted surviving cover u < v, temporarily delete that comparison. This is still transitive and u cannot reach v. Any feasible completion has a route as above within the R interval from u to v. Its first exit from the current region reachable from u must be a new local comparison. Its tail is either u or a target of F and its head either v or a source of F. The dual cut uses entry into the region reaching v. Branch over all such allowed crossings on any one cut, choosing a small cut. Each branch stays within R and strictly increases the order. The routing lemma ensures some branch is contained in every feasible completion. Memoize closures, prune by monotonicity of height and loss, return an explicit inexact result if capped.

Deleting just adjacent chain links misses legitimate shortcuts. With foreign requirements 0→3 and 2→4 on teams AAABB, chain along 0,1,2,4,3. To keep only 2→4 use 0→2 and 4→3, leaving job 1 free. Keeping adjacent links alone forces job 1 into the critical chain.

## Evidence

Run python3.13 -B -m unittest test_unorder. All 4,007 naturally labeled instances with partitions and schedules through four jobs plus 392 seeded cases at five through eight agreed with enumeration of all allowed local edge subsets. Examined 33,003 subsets. Direct shortcuts strictly beat the best adjacent-link subset in 89 cases.

Use the same chosen chains as RECHAIN on d6036f206787580a4b0f6d8548b43e1579589ecf. Independently checked relation containment, foreign cover equality, resulting height, a fresh guarded replay and ONLINEVOTES count on L. Both loss columns are relative to P.

| teams | assignment | notices | height R | height Q | loss R | loss Q | states | exact |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2 | bands | 1 | 247 | 165 | 2557 | 115 | 7 | yes |
| 2 | random | 95 | 210 | 178 | 2670 | 343 | 370 | yes |
| 4 | bands | 7 | 239 | 166 | 2074 | 241 | 30 | yes |
| 4 | random | 172 | 182 | 170 | 2480 | 491 | 20000 | capped |
| 8 | bands | 14 | 231 | 167 | 1836 | 493 | 31 | yes |
| 8 | random | 211 | 174 | 170 | 2384 | 443 | 20000 | capped |
| 16 | bands | 30 | 225 | 168 | 1628 | 407 | 4361 | yes |
| 16 | random | 248 | 171 | 165 | 2141 | 496 | 2426 | yes |

Out of 17,770 comparabilities added by chaining, only 3,029 remain across the eight designs. These are modeled ownerships. The certificates concern each fixed R and F. They do not optimize across all possible orderings or all protocols at a height budget.

Sun Dec 20 01:26:12 UTC 2026 parent b2eedc87c77d2d682e16a88b58663c7af6946646be9b8d745a8c992fd4727e51 new edc6e0e23200a0dcbb8d2b283f8658fca5e20fa949af127b1e4887b16b951477 op 3504. Clean CLI MCP 2bb27f6. Verified 622 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 643 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol unorder_review supplied the routing lemma and forward cut. Two Git cases capped. Next use antichains of entire routes.

Evidence manifest SHA-256 70249335340ff5ac6870395b6ea765d37863b2a5cb6f864d0e69f4eabfa5b274.
