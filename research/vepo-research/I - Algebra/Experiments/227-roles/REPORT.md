# Control a small interface without serializing it

Keep the CONTROLSET objective of fewest distinct jobs participating in additional precedence edges. Then, among solutions using that many jobs, minimize newly comparable pairs including transitive effects. Count jobs on the actual specified edges, not all jobs whose reachability changes. Keep the original job dependencies as the execution and proof model.

## Partitioning the witness endpoints

For each canonical accepted order Q extending base P, every missing cover x < y needs a left endpoint a at or above x in P and a right endpoint b at or below y in P. Assign one variable per such role. By CONTROLSET a solution supplies these endpoints via the first and last added edges on a path. The shortcut a < b is already implied, so using just these shortcuts adds no comparisons. Conversely the shortcuts suffice.

Partition roles by equal endpoint. When assigning the next role try each existing class with nonempty intersected domain, or start one more. Left candidates must not be at or above y in Q, and right candidates must not be at or below x. At a completed partition keep only P-minimal common choices in a purely left class, only P-maximal choices in a purely right class, and all choices in mixed classes. Reject cycles when imposing the shortcuts.

**Dominance.** Take the exact equality partition of the witnesses of any optimum. Replacing a purely left representative a by a minimal common a′ at or below it and a purely right b by a maximal common b′ at or above it preserves each proof. Each new edge follows from a′ ≤ a < b ≤ b′ in that optimum. Thus the resulting closure adds no more comparisons. Coincident representatives across classes are allowed. Although a particular branch may end up with fewer jobs than classes, the optimum has a surviving exact partition with at most its support size in classes. This justifies pruning more classes than the incumbent, and adding a bound from mutually disjoint remaining domains disjoint from all existing class domains. The argument depends on growing partitions one role at a time.

Seed with a bounded CONTROLSET search. If that separately proves minimum support, reject a Q already losing at least the incumbent number of pairs. Also a left candidate a inevitably implies a < y and a right b implies x < b. Reject individual choices if this consequence alone would already cost too much. Counting newly implied comparisons uses the predecessor by successor product minus existing relations. Without proof of minimum support, a more expensive secondary cost is no reason to prune.

## Results

Run python3.13 -B -m unittest test_roles. Enumerated 3,306 pairs of base and target posets through four labeled jobs. The oracle scanned 706,916 candidates before filtering. For every extension of the target, its required support is exactly the endpoints of its covers absent from the base, because such edges cannot be obtained by a longer path within that extension. All optimal objective pairs matched. Replaying just the returned edges on the base gave exactly the reported closure.

For d6036f206787580a4b0f6d8548b43e1579589ecf the schedule language is the union of all globally minimum notice schedules from CONSIDER. Verified each returned edge set by closure and accepted-order containment, then replayed one extension through online approvals and full guarded-plan composition. Depth is descriptive. The comparison word is the representative from CONTROLSET.

| teams | assignment | notices | jobs | prior word pairs lost | new pairs lost | height | search calls |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 5 | 100 | 93 | 164 | 1 |
| 2 | random | 104 | 23 | 423 | 259 | 173 | 1567 |
| 4 | bands | 12 | 5 | 67 | 65 | 164 | 1 |
| 4 | random | 188 | 26 | 1190 | ≤365 | 172 | 100000 |
| 8 | bands | 22 | 14 | 285 | 186 | 165 | 4 |
| 8 | random | 235 | 18 | 1006 | 755 | 165 | 7856 |
| 16 | bands | 44 | 21 | 716 | 143 | 165 | 1394 |
| 16 | random | 263 | 7 | 237 | 237 | 166 | 2 |

Every support size is now proved minimal, including the previously capped sixteen-team banded case. Seven secondary minima are proved. The four-team random assignment hit the cap after finding a 365-pair witness. The original unseeded search at the same cap reached only 29 jobs there. With the support seed it reaches the proven 26 jobs but still leaves a secondary gap. The direct-controller decisions need not follow implementation-level job identifiers outside this frozen history.

Sun Dec 20 01:06:17 UTC 2026 parent f6b9c231a005fad25935442f05e618dfdc075352ca3babce777db4f2affe862a new 3ff13b715b4d64fdb7023ae0e10ffbf3471a630db32dd7c8c699949c09d94658 op 3493. Clean CLI MCP 2bb27f6. Verified 604 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 625 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol roles_review confirmed the partition bound and extremization. Initial and seeded runs retained. Next solve the remaining case by proxy-edge branching.

Evidence manifest SHA-256 2c1491798362ff384ede1b4353c231f4406d9b395695ca70368c88b14b85a9d5.
