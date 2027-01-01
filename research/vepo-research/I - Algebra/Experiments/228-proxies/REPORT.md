# Minimum transitive impact under an endpoint budget

Use the ROLES model. Fix at most k jobs on additional edges. For each canonical target Q enumerate proxy pairs for each missing cover x < y. A pair a,b with x ≤ a and b ≤ y in the original precedence P proves this cover when a < b is imposed. Search with Q already present. At a leaf, every Q cover is implied by P and the selected pairs, so removing Q from the inputs to transitive closure gives exactly the same result.

## A simultaneous dominance rule

At each node retain all individually feasible pairs per remaining cover. Check acyclicity with the current closure, the endpoint budget, and whether adding just that pair already costs as many new comparisons as the best complete solution. A pair already implied on selected endpoints may satisfy a row immediately, recording the pair for subsequent replay. Disjoint unused domains of left and right roles yield a packing bound on new endpoints.

Choose a row to branch on. An unselected job a appearing exclusively as a left endpoint throughout the active options may be excluded from this row if there is a strictly earlier job a′ in P still at or above **every** x whose row could use a. Similarly exclude an exclusively right endpoint if a strictly later job could take all its right roles.

Why can all such exclusions be applied at once? Among optimal completions improving on the incumbent minimize the sum of topological ranks of the remaining chosen left endpoints minus the ranks of the right endpoints, counting occurrences. Every such completion's options survive the individual filters. If the chosen row uses a discarded left endpoint, replace it throughout that completion by a′. This removes a from the support, introduces at most one job, and all replacement edges were already implied. It cannot create a cycle or increase the objective. It strictly decreases the rank potential. The dual argument handles right endpoints. Thus at least one optimum survives even simultaneous exclusions. The proof uses both roles and all outstanding demands, and protects previously selected endpoints.

The initial implementation excluded only private endpoints, and did not apply individual cost filtering. The revised method also removes shared choices. Search orders by small surviving domain and prefers reuse. The search is still exponential. On exhaustion refine returns a feasible incumbent if found and an explicit inexact flag.

## Evidence

Run python3.13 -B -m unittest test_proxies. Across every base-target pair of posets through four labeled jobs and every endpoint budget checked 16,438 price or infeasibility answers against literal refinements. There were 3,306 poset pairs, 706,916 refinement candidates before filtering and 27,788 search calls. Verified closure from just the selected edges whenever feasible.

On d6036f206787580a4b0f6d8548b43e1579589ecf use each proven minimum support budget from CONTROLSET and ROLES. All eight secondary optima are now proved. The search call counts exclude earlier generation of the canonical target families and work within a node. The comparison measures the two revisions together with their respective filtering rules. Replayed direct edge insertion, target inclusion, actual online price and the guarded plan on one extension per result.

| teams | assignment | updates | endpoints | minimum pairs lost | height | initial calls | revised calls |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 5 | 93 | 164 | 249 | 5 |
| 2 | random | 104 | 23 | 259 | 173 | 2479 | 50 |
| 4 | bands | 12 | 5 | 65 | 164 | 17 | 4 |
| 4 | random | 188 | 26 | 354 | 171 | 100000 capped | 203 |
| 8 | bands | 22 | 14 | 186 | 165 | 70 | 40 |
| 8 | random | 235 | 18 | 755 | 165 | 99127 | 134 |
| 16 | bands | 44 | 21 | 143 | 165 | 756 | 21 |
| 16 | random | 263 | 7 | 237 | 166 | 6 | 6 |

For the four-team random assignment the earlier total word lost 1,190 pairs, the best prior partial control lost 365, and 354 suffice and are necessary. Height describes the selected schedule. The model prices original readiness notices separately from imposing precedence. A new cross-team precedence may itself require communication in a deployment.

Sun Dec 20 01:11:40 UTC 2026 parent 3ff13b715b4d64fdb7023ae0e10ffbf3471a630db32dd7c8c699949c09d94658 new f4b8eee166287e9e9cd2774c92407194a5188f45caf833021b7eb8de0994700b op 3495. Clean CLI MCP 2bb27f6. Verified 607 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 628 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol proxies_review confirmed private replacements. Sol simultaneous_review supplied a potential proof of the strengthened rule. Initial implementation capped on four random teams, revised implementation closed the gap. Next price actual local execution.

Evidence manifest SHA-256 3a8943c4230e16931ac0bb83034eb17fbfeaaa09b8069526043789b09bdf0460.
