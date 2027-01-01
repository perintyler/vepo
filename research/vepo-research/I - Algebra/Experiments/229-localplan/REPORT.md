# Can optimal notice counts survive asynchronous execution?

Yes under the sender-history contract of ONLINEVOTES, without any ordering messages. Fix a finite precedence P, known ownership, initial labels and an add-only run with honest actors. Approvals must answer original readiness for **all** P prefixes when current, and be safe when independently delayed. Local dispatch policy can impose additional constraints. Charge changed directed labels at source. Exclude installation, transport retries, bytes, dead actors, task work and alternative schedulers whose approvals only have to work for their own reachable prefixes.

## Compilation and execution

Take the STUCK minimum, then an ANTICHAIN witness at that price, preferring short height then few new comparisons. Every witness edge i < j compares a direct parent to a sender prerequisite on the same channel. In particular its endpoints are local to one team. Every cover of the resulting closure Q absent in P is one of these edges, since transitive paths with intermediate vertices cannot be covers. Consequently the optimum is attainable using local blockers alone. Directly minimizing proxy endpoints as in PROXIES can lose this property.

Deploy separate actors. Each knows its local parents and blockers, incoming tests, and outgoing window counters. No actor sees any other actor's running state. Send every eligible outstanding approval on a channel whenever an outstanding window reaches its deadline, the last completion of its D, counting maximal prerequisites. Eligibility is completion of all direct parents C. Intersect received veto masks. This is a state-based semilattice merge in reverse inclusion, as in [Shapiro et al., section 2.3.1](https://www.lip6.fr/Marc.Shapiro/papers/2011/Comprehensive-CRDTs-RR7506-2011-01.pdf#page=12). Packets on a channel are nested, so the result is its newest delivered label, irrespective of duplicates and reordering. Authenticate and isolate each plan and run externally.

Every approval implies completion of all original parents. Every enabled original job is approved with fresh labels since all its deadlines are then met. Enforcing blockers therefore keeps the completion order inside Q. For progress choose a Q-minimal unfinished job. Every incoming test must have sent its approval because all D are finished. Eventual delivery of that or a newer label, plus fair dispatch and termination of started jobs, prevent a permanent stall. An acyclic union matters even if each local constraint system is acyclic. Independent events may be linearized with sends at completion.

By construction every extension of Q has a grouping at the minimum price. ONLINEVOTES is optimal on that extension and the resulting changed-label count cannot go below the global minimum. Where UNSEEN certifies, the matching lower bound also covers unrestricted deterministic causal labels under the original contract. It does not follow for a redesigned precedence graph. A caller supplying its own blockers to network gets safety and liveness without the optimality guarantee. Input closures are trusted and the exponential design search can abstain by budget exception.

## Evidence

Run python3.13 -B -m unittest test_localplan. The asynchronous oracle checks all naturally labeled posets and team partitions through three jobs and three larger fixtures. Duplicating every packet twice in total and exploring all delivery and dispatch choices gave 995 distinct states across 43 instances, 3,791 decisions and 125 drained terminal states. All drained terminals completed at minimum price. A five-job case requires local order 1 before 0. Two individually feasible local edges can close a global cycle, tested at four jobs.

Replay d6036f206787580a4b0f6d8548b43e1579589ecf with 249 jobs and 1,756 guarded edits. CHANNELS owners, seeded dispatch with newest-first pending delivery and two copies each. All eight designs certified by UNSEEN. Each guarded composition matched the original target. A probe tests one incomplete job after a local event or at initialization. Stale counts copies arriving behind a strictly newer version.

| teams | assignment | blockers | height | sent | delivered | stale | probes | blocked |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 4 | 164 | 3 | 6 | 3 | 16288 | 15821 |
| 2 | random | 16 | 171 | 104 | 208 | 75 | 24748 | 24352 |
| 4 | bands | 3 | 164 | 12 | 24 | 6 | 9203 | 8749 |
| 4 | random | 18 | 167 | 188 | 376 | 90 | 17166 | 16812 |
| 8 | bands | 9 | 165 | 22 | 44 | 13 | 5151 | 4701 |
| 8 | random | 12 | 165 | 235 | 470 | 77 | 10023 | 9706 |
| 16 | bands | 12 | 165 | 44 | 88 | 13 | 3161 | 2774 |
| 16 | random | 4 | 166 | 263 | 526 | 30 | 6119 | 5807 |

The 871 sends coexist with 88,722 blocked probes. This polling cost motivates indexing the receiver too. These are event counts from simulation of one real history, with modeled teams and no network performance measurement.

Sun Dec 20 01:14:31 UTC 2026 parent f4b8eee166287e9e9cd2774c92407194a5188f45caf833021b7eb8de0994700b new f78c0f0c6420ac28aff5b6f1793c5dea6477a162f95e681b7dc26af3bfbec299 op 3497. Clean CLI MCP 2bb27f6. Verified 610 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 631 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol localplan_review validated progress and flagged trigger precision. Pilot fixture lacked closure, corrected and validated. Next replace polling with watches.

Evidence manifest SHA-256 c4ac2442b68ae35a8f1508d822df6db07bf2a017f6921c8e94f6cf49382f0989.
