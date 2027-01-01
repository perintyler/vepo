# Ten live states suffice and are necessary

On the 249 Git jobs of CUTRANK, a topological reorder lowers peak public state count from 19 to **10**. Four bits suffice in place of five. The same count is the optimal live width of a layered automaton reading one completion bit per job, recognizing exactly the valid down-sets. Even nondeterministic recognition in a fixed topological order cannot use fewer live states at any cut.

## Two views of the same cut

At an ideal prefix A with remaining jobs B, write N(b) for b's A predecessors. A prefix assignment picks an ideal X in A. The set Z of blocked future jobs is the union of the future up-sets of all omitted A jobs. Its complement C in B consists of the jobs with N(b) contained in X. It is the largest possible suffix completion. The live suffix language consists of all B ideals contained in C.

Map C to U, the union of N(b) over C. Then C is exactly the set of b with N(b) contained in U, since U is contained in X. Conversely for any union U of neighborhoods, X=U realizes a C whose neighborhoods have union U. Thus the set of blocked masks is in bijection with the public signatures in CUTRANK. This includes the empty union.

For each reachable blocked mask take an accepting computation on a realizing prefix followed by its largest suffix C. If two such runs shared a state at this layer we could splice both crossed runs. One would require a completion outside its largest suffix. This is the [fooling-set argument of Glaister and Shallit](https://www.sciencedirect.com/science/article/pii/0020019096000956). Count only states on accepting computations. Missing transitions can reject, and a total deterministic recognizer may need a dead state.

When scanning a ready job j, its inclusion preserves the mask and is allowed exactly when j is unblocked. Omitting j is always allowed and adds its successors, dropping j from the mask. Thus residuals.advance constructs all live states of the next cut directly. The family depends only on that cut.

## Optimizing a history

Search the ideal lattice by bottleneck distance, charging each vertex its number of live states. A vertex first discovered from a popped predecessor already has an optimal label. Every incoming arc applies the same nondecreasing map taking the maximum of predecessor cost and that vertex's fixed charge. A cheaper predecessor would have been popped earlier. Prefer deeper prefixes at equal peak. Isolated jobs can go first without loss because deleting their positions preserves the counts on the remaining cuts.

A witness permutation proves the upper bound. For peak K greater than one, return the set of prefixes reachable below K after the isolated jobs. It contains the start and excludes the goal. Every outgoing successor outside the set must have price at least K. The checker enumerates immediate legal steps independently and recomputes prices by unions of predecessor neighborhoods, without using the search's residual updates. K=1 follows from the empty union. Complexity may be exponential and search budgets raise on exhaustion.

## Evidence

Run python3.13 -B -m unittest test_residuals. The first small oracle caught a readiness check including the candidate's own reflexive dependency. Excluding that bit restored the two-job chain. After correction compared optimal peaks to CUTRANK on 1,099 forward-edge DAGs through five jobs. Verified 104,333 prefix transitions against direct enumeration of the largest possible suffix for each prefix assignment, including 10,105 complete schedules.

On d6036f206787580a4b0f6d8548b43e1579589ecf, search discovered 18,720 prefixes and processed 129,196 residual rows. The lower certificate has 12,575 interior prefixes and 6,060 distinct boundary prefixes. Path and boundary validation used 185,022 candidate unions. The chronological and chosen schedules have 1,899 and 1,338 live states summed over all layers, respectively. This saves 561 states, with no claim of minimum total. The panel regenerates the complete permutation and certificate.

Recomposed all 249 atomic jobs containing 1,756 edits in the optimized order. The exact compiled guarded plan matched the chronological plan, preserving its acceptance domain and final updates for every input in the flat edit model. This does not preserve chronological intermediate trees, commit identities, arbitrary merge behavior, or observations of internal cache state. Counts refer to abstract states, not native execution times.

Sat Dec 19 23:27:18 UTC 2026 parent fad9a39f510bb787e89505aa99d82b7798952cf466fc8105bd5a057417d45cc4 new f29c109a78ce52cd424b2a59f85f05cc7aa5acc828d22bc2ad80eea5ed6381c0 op 3450. Clean CLI MCP 2bb27f6. Verified 520 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 538 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol residuals_review gave the accepting-run proof. Next build a parallel validation algebra with exact message bounds.

Evidence manifest SHA-256 1a499aea0c7058ca2a707e73b25cdf5ebdedd7e7f3032c6b8cffb3c2a3ae6e16.
