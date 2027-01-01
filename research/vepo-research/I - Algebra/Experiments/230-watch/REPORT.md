# The price of waking a blocked job

Instead of polling every unfinished local job for readiness, give each blocked job one subscription to a missing prerequisite. On the watched event, charge one job wake. Find another missing prerequisite, or add the job to the enabled set. Completion consumes the job once. At all times, outside event handling, a waiting job has one watch and an enabled job none. This follows by induction because no missing event can be skipped during a replacement scan and a satisfied event never becomes missing again. A channel can approve many jobs in one packet, so keep a bitmask of watching jobs and intersect it with the current veto mask to retain just unresolved watches.

The indexing idea is related to the watched literals of [Moskewicz et al., Chaff](https://www.princeton.edu/~chaff/publication/DAC2001v56.pdf). Here testing a monotone conjunction for full satisfaction only needs one outstanding blocker. The question is how many times that blocker must change.

## Exact oblivious minimax cost

Assume distinct one-shot events in each job, known subscriptions before any delivery, no precedence restrictions, a single watch per pending job held until its event, and no knowledge of the future. Charge per woken job regardless of overlap. The adversary fixes a global permutation without seeing the random choices. The minimum worst-case expected total wakes is the sum of H(d) over jobs, where H(d) is the sum of 1/r for r from 1 to d and d is the number of events for that job.

Use a uniformly shuffled priority list per job. For any fixed permutation, among r remaining events the first in priority is uniform. The next arrival for the job therefore wakes it with probability 1/r. Sum over positions. Conversely choose a uniform global delivery permutation. Given any prefix and independent private coins, the next event for each job in its restricted order is uniform over its remaining events. Any watch policy has the same expectation under this distribution. Thus some fixed permutation costs at least the claimed expectation. No independence between jobs is required. For a fixed atomic batch of b of r remaining events, fully recorded before any rearming, the contribution for this policy becomes b/r.

The upper bound still applies to any fixed serial order with precedence. A known last event can reduce the price to one. An adversary watching the choices can instead force d wakes for a single unconstrained job by always delivering the current watch first. Dispatch policies depending on watch costs or arrival timing need separate analysis. These bounds concern job wakes, excluding packet callbacks or the cost of learning which events arrived.

## Checks and tradeoff

Run python3.13 -B -m unittest test_watch. All 15,017 priority and arrival permutation pairs through five prerequisites matched readiness and incidence accounting at 74,421 steps. Both row and column averages were exactly harmonic. Repeating LOCALPLAN's 43 instances with fixed seed 230 agreed with the direct eligibility test throughout 995 states.

On d6036f206787580a4b0f6d8548b43e1579589ecf reran the same seeded schedules, comparing every unfinished local job on initialization and each affected team event. Every decision matched. LOCALPLAN metrics exactly reproduced, including 871 sends. The comparison uses simulated actors and eight ownerships. For each assignment the final replay again checks the original guarded plan.

| teams | assignment | poll probes | incidences | wakes | expectation |
| ---: | --- | ---: | ---: | ---: | ---: |
| 2 | bands | 16288 | 304 | 276 | 269.233 |
| 2 | random | 24748 | 298 | 265 | 267.200 |
| 4 | bands | 9203 | 303 | 271 | 268.867 |
| 4 | random | 17166 | 303 | 272 | 269.750 |
| 8 | bands | 5151 | 308 | 270 | 270.533 |
| 8 | random | 10023 | 307 | 276 | 271.667 |
| 16 | bands | 3161 | 308 | 277 | 271.367 |
| 16 | random | 6119 | 296 | 265 | 267.000 |

Deployment can omit all 91,859 scan probes made by the control. There were 1,992 initial arm operations, 2,172 subsequent wakes and 2,427 prerequisite inspections total. A simple counter needs 2,427 prerequisite decrements. The watch saves 255 callbacks relative to that count but still inspects each incidence once over the run. It also pays for shuffling, readiness set operations, and event mask operations over up to 249 job bits. There is no measured runtime advantage over counters. With mostly single prerequisites, the main opportunity is eliminating polls.

Sun Dec 20 01:16:47 UTC 2026 parent f78c0f0c6420ac28aff5b6f1793c5dea6477a162f95e681b7dc26af3bfbec299 new fa345843a25b661f95b0a06cec9b85859bb9c6de21aa0ee22199c8af193c584b op 3498. Clean CLI MCP 2bb27f6. Verified 613 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 634 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol watch_review proved the common adversary lower bound and clarified adaptive and atomic delivery. Next investigate precedence via dimension.

Evidence manifest SHA-256 ba54826985f00cb5a94920bf369bdef2f77065d2143e851d70759fb986df8bc7.
