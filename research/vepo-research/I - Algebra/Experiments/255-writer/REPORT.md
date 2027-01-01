# Independent writers, shared finish times

A static channel has a set of writer jobs and a set of reader jobs. On a route, each earlier writer precedes each later reader. A job reads the maximum over its input channels or zero, adds its nonnegative duration, then updates every output channel by maximum with that finish. Distinct writes commute. A channel is a mathematical register for the route recurrence. Running this online with unannounced future choices would require a separate readiness protocol. This differs from the direct team notices in CHANNELS.

## Exact number for preserving all orders

Use SYNCLABEL's possible covers as graph vertices. Two obligations (a,b),(c,d) conflict just when there exists a route with a earlier than d but incomparable, or one with c earlier than b but incomparable. The two within-role pairs no longer matter. Any feasible channel assignment gives a proper coloring by selecting one witnessing channel per cover. Conversely every color supplies a channel with all its sources writing and targets reading. Every cross comparison it adds is safe, and it supplies every required cover. This is a partial Boolean matrix cover with don't-care entries for pairs never in the indicated order or already ordered indirectly on every co-occurrence. Compare [Eppstein, Goodrich and Meng's coloring of biclique covers](https://arxiv.org/abs/cs/0507051). The route union of covers and existential directed prohibitions supply the required and forbidden entries.

Even on a fixed route the gain over symmetric labels is unbounded. Take n mutually independent jobs followed by n mutually independent jobs with every first job preceding every second one. Use a private file for each such pair. All n² pairs are covers, no two of which can share a symmetric label. One directed channel suffices.

## Strongest simultaneous lower bounds

Minimize each channel independently at joins. Give each reader b a private channel fed by every earlier possible writer a except those forbidden for b. Here earlier possible means some route prefix can contain a before b. These channels are legal and include all covers. Once forbidden pairs are known, construction takes polynomial work. For each old channel read by b, its relevant producers are a subset of the new ones. On all prefixes that can reach b, inductively the new value dominates that old channel. Every corresponding update uses a weakly greater finish and additional max-writes cannot decrease the value. Independent minima preserve the inequality. This proves simultaneous optimality for all reachable jobs on complete routes by topological induction, also with a separate height coordinate. The code assumes a reachable sink. As usual, remove dead arcs before interpreting guarantees on jobs.

The strongest directed pass solves ENRICH's n-stage example exactly. At each stage each possible unit job writes to the next synchronizer's register. Every route supplies at least one such update. Their maximum is retained at the join even though no legal symmetric label could include both jobs. Thus directed abstraction can improve by an unbounded factor even over all maximal symmetric cliques.

Sol writer255_review verified the induction and found a limit with just two files. Repeat n diamonds, each choosing two unit toggles on x or two on y. All branches restore the same snapshot. Every route has height twice the larger branch count, so the optimum is twice the ceiling of n/2. Each reader's possible earlier writers are confined to its own file on co-occurring paths. Every join has a branch avoiding updates for that file, giving minimum zero on entry to the next stage. Abstract height remains two. No exact static channel assignment with this independent-minimum abstraction closes the gap.

## Evidence

Run python3.13 -B -m unittest test_writer. On 4,164 two-file graphs from SYNCLABEL the directed optimum matched exhaustive route signatures using 8,279 candidate channel assignments. For six-job graphs testing up to one channel suffices since the two actual files give an upper bound. Both synthesized and strongest assignments preserved the literal order on every route. The strongest pass dominated all tested alternatives. It never improved strictly on maximal symmetric cliques on these tiny graphs. ENRICH's larger separation was checked through six stages.

At d6036f206787580a4b0f6d8548b43e1579589ecf, 1,158 possible covers induce 47,389 conflicts. Greedy bounds 11 to 14 closed at **14 channels** by a 14-clique found in 14 branching nodes. This minimum uses 1,315 read and write incidences combined. These count a read plus a write separately even for symmetric labels.

| Assignment | Incidences | Terminal height lower bound | Job starts below strongest |
| --- | ---: | ---: | ---: |
| Real | 10258 | 4737 | 52 |
| 19 symmetric | 1842 | 4611 | 341 |
| 19 extended | 4658 | 4737 | 0 |
| 14 directed | 1315 | 4462 | 340 |
| One per reader | 127553 | 4737 | 0 |

These are abstract bounds. The exact minimum remains 4,741. The extended 19-label solution already reaches the strongest possible start vector in this model. Next ask how few directed channels can realize the same bounds, as distinct from preserving all concrete orders.

Sun Dec 20 02:39:16 UTC 2026 parent 454017148d040046b16223844507a5a59b1264efb8d38efba89b6569cc0d5c63 new 42f30a1b255ae6c0463bbd508b88c049c2e3a742fac58f4628d58635719eade2 op 3539. Clean CLI MCP 2bb27f6. Verified 688 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 713 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol writer255_review confirmed the monotone comparison and supplied the two-file gap. Next preserve strongest floors with few channels.

Evidence manifest SHA-256 8c07561c66c1a5097655cf30fa14fbcb3722b5bfcffbaca23c727c308679d47f.
