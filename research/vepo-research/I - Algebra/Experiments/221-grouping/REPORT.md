# Reorder the work and optimize the messages together

Use the positive votes of ONLINEVOTES. A vote has release set C of local direct parents and deadline set D of all local prerequisites. Optimize over all legal global job orders. Whenever UNSEEN certifies the workload, this also minimizes the unrestricted directed price with independently stale safety. Requiring a preselected fixed order is no longer necessary.

## Search over partitions

Group votes by the notice that will pay for them, never mixing channels. In a fixed order, a group is feasible iff its last release, over the union of its C sets, is no later than the last member of **each** D. Fire at that last release. Every paid grouping induces such a partition, and a partition into g feasible groups permits at most g notices. Thus minimizing group count suffices.

Given a grouping, peel the order backwards. Remove any maximal remaining job c such that, for each group with c in its releases and each deadline D in that group, either c belongs to D or D already intersects the removed jobs. Each condition simply states that when the first release is peeled, all deadlines must have been reached by then. Later releases in that group pass automatically. Any eligible job remains eligible as other jobs are removed. Consequently one may move any eligible job to the front of a successful continuation. Greedy failure proves infeasibility. Reachable removed sets are accessible and closed under unions by concatenating two peel sequences and skipping repeats. They form an antimatroid on the reachable jobs. Compare the Horn-rule construction of [Yoshikawa, Hirai and Makino](https://arxiv.org/pdf/1508.05465). Each reverse prerequisite here is a singleton obligation or a requirement to intersect a deadline. The application is to synthesizing a software order from jointly proposed notice groups.

For one group let L be the downward closure of the union of releases. A maximal element of L must belong to every D contained in L if it is to finish the group's releases. Conversely any such element can go last within L and everything outside L can wait. This gives a cheap exact single-group test. A D contained in L that excludes that element would expire too early even if outside jobs were interspersed.

Pair compatibility alone fails. On independent a,b,c take singleton releases a,b,c with deadlines ab,bc,ca respectively. Every pair works but no last release belongs to all three deadlines. No example needs fewer than three votes. For two jobs either the order is fixed and interval intersection suffices, or pairwise compatible nonempty deadlines share a job that can go last.

## Complexity and implementation

Even without relay issues the schedule problem is NP-complete. Put a hitting set universe on one independent sender and one receiver job per nonempty set requiring exactly its members. Each deadline is also its release. Last members chosen by any order hit all sets, and placing a hitting set last costs at most its size. The instance has height two. Given an order, interval stabbing computes the price. The upper and compulsory prices agree in this reduction.

grouping.optimize deduplicates identical votes. Within each channel seed distinct groups by a greedy clique of mutually incompatible votes. Search the remaining assignments to these groups or a new group, rejecting infeasible individual groups. Test joint feasibility at complete partitions and reprice successful orders. The clique seeds can always be relabeled in a valid partition, so exhausting the branches below the incumbent proves optimality. On budget exhaustion return a feasible order and a lower bound. Each probe is a pair, extension, or complete peel check, not a fixed unit of time.

## Evidence

Run python3.13 -B -m unittest test_grouping. Comparing with permutation search gave exact answers on 2,029 inputs, all naturally directed edge subsets and partitions through four jobs plus one seeded two-team assignment per edge subset on five. Of these 55 improved over index order. For all 1,330 triples of abstract windows on three independent jobs the one-group test and peeling matched enumeration. There were 57 pairwise compatible failures.

On d6036f206787580a4b0f6d8548b43e1579589ecf each returned order was checked for legality, actual ONLINEVOTES change count, and equality of the composed guarded plan for all 249 jobs and 1,756 original edits. UNSEEN certifies every panel. Lower limits are clique counts. Two designs hit the cap and retain chronological incumbents in this run. Previously known RESIDUALS orders give 109 and 193 in those cases.

| teams | assignment | chronological | returned | lower | probes | proved |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 2 | bands | 3 | 3 | 3 | 10 | yes |
| 2 | random | 110 | 110 | 103 | 24000 | no |
| 4 | bands | 12 | 12 | 12 | 34 | yes |
| 4 | random | 195 | 195 | 187 | 24000 | no |
| 8 | bands | 22 | 22 | 22 | 50 | yes |
| 8 | random | 241 | 235 | 235 | 552 | yes |
| 16 | bands | 44 | 44 | 44 | 51 | yes |
| 16 | random | 264 | 263 | 263 | 166 | yes |

No claim on latency, throughput or payload size. The two unresolved instances motivate factoring the partition search before raising its limit.

Sun Dec 20 00:46:59 UTC 2026 parent 080537753c44885411e371d2f5023db084a564948bb4f4a68bda9cde8fda34ba new 5a4d92eff67e317048051af8daffc7f14e1e329d15011a26002e5d0c9590916f op 3483. Clean CLI MCP 2bb27f6. Verified 586 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 605 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol grouping_review confirmed peeling and gave the pairwise counterexample. Next avoid enumerating equivalent partial partitions.

Evidence manifest SHA-256 60635dcd973484a1bf09f583ae10ac6988e5c6e6de7355350455dda50ac4f381.
