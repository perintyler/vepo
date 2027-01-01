# The exact number of updates needed for add-only authorization

Two teams own complementary sets of jobs in a finite partial order. The current joint ideal is valid. Each publishes a static function of its own completed jobs. The other team must be able to authorize any local single insertion using only that function and its own state. Deliver each label change before subsequent decisions. Count changes after initialization over an arbitrary topological insertion trace. This is a sequential validity model. The labels cannot assume that proposals follow the measured trace.

## Last prerequisite theorem

For each job j form the set of maximal prerequisites on the opposite team, dropping empty sets. Use the full order. The least number of notices on any fixed trace is exactly the number of distinct jobs that finish last in at least one of these sets. One pair of label functions attains this on all traces.

For sufficiency send the set of remote jobs whose prerequisites on the sending team are complete. Test local prerequisites separately. Several newly satisfied jobs can travel in one notice. For necessity consider an insertion p releasing at least one opposite job. Take a minimal newly released job q. In the actual state immediately before p, add every missing strict receiver predecessor of q. Each of these already has all sender prerequisites satisfied, by minimality of q among newly released jobs. The enlarged receiver state is compatible with both adjacent sender states, and q is absent. It can authorize q only after p. Thus the sender label must change.

This differs from counting each crossing cover once. For a chain with teams meeting at one boundary there is one notice. With k sender jobs all required before a single receiver job, one notice also suffices despite k crossing covers. Individual updates may carry multiple readiness bits.

## Exact optimization and hardness

Use a hyperedge per nonempty maximal prerequisite set. In reverse order choose a maximal job within the union of remaining edges. It earns one notice and discharges every edge containing it. Recurse on the union of the undisposed edges. Any topological order of that support extends to the full remaining order by inserting predecessors as needed. No dropped vertex occurs in any remaining edge. Memoization by support suffices since the active edges are precisely the original edges fully contained in it. The search is exponential in the support size with explicit limits.

Already on height two put the vertices of a graph on one team, with one second-team job per edge requiring its two endpoints. Every notice set covers all edges. Ordering all vertices outside a minimum cover first and the cover last achieves that size. Hence the decision problem is NP-complete by [Karp's node cover problem](https://doi.org/10.1007/978-1-4684-2001-2_9), with the schedule as a polynomial certificate.

Separate directional optima may conflict. Use two teams {a,x,u} and {b,y,v}, with a before y, b before x, both b and y before u, and both a and x before v. One notice per direction would require x before a and y before b. These two priorities create a cycle with the given prerequisites. Three notices suffice, for example in order a,y,b,x,u,v.

## Checks

Run python3.13 -B -m unittest test_notices. For 1,098 team assignments across forward-edge orders through four jobs, checked 3,650 adjacent sender comparisons by literal receiver conflicts. Compared 5,222 complete schedules with the optimizer.

At d6036f206787580a4b0f6d8548b43e1579589ecf use the band assignments of OVERLAPS. After finding no improvement on these, added a fixed seeded random assignment and a seeded eight-band perturbation. Recompiled all eight witnesses to the identical chronological guarded plan.

| assignment | crossing covers | chronological both toggle directions | chronological add only | best add only |
| --- | ---: | ---: | ---: | ---: |
| 2 bands | 7 | 6 | 3 | 3 |
| 3 bands | 13 | 11 | 4 | 4 |
| 4 bands | 20 | 20 | 11 | 11 |
| 5 bands | 26 | 27 | 13 | 13 |
| 6 bands | 29 | 24 | 11 | 11 |
| 8 bands | 35 | 35 | 17 | 17 |
| seeded random | 146 | 168 | 105 | 98 |
| seeded perturbation | 79 | 97 | 62 | 58 |

In these cases directional optima were jointly attainable. The random assignment had 131 support jobs but visited only 229 states and 431 transitions. Reordering saves seven notices there. The larger differences against arbitrary toggles come from narrowing the permitted future operations. These counts exclude payload size, transport, simultaneous local changes and effects outside the guarded order.

Sat Dec 19 23:51:51 UTC 2026 parent 4c3dcbaf8fe501f92e3e935d4003ba706ad46122bf0bfd30f3fc82ad349c71c5 new fa20e2a935145aa14e3d5bfeca0016e0b5850ba1cdf8f574db25d0830fb04831 op 3462. Clean CLI MCP 2bb27f6. Verified 544 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 561 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol notices_review independently supplied hardness, direction conflict and lower bound. Next separate multicast from private channels for more than two teams.

Evidence manifest SHA-256 f82f74ecc2ba06a6b44f4f21cd49c4e6e099f61a6e0c01417a1d9dd9939a2b2a.
