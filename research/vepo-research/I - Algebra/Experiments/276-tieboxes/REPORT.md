# Independent certification of a three-cost frontier

A candidate list consists of distinct incomparable triples in a finite nonnegative integer box. Query all candidates as inclusive upper caps and require a positive count for each. Query the maximal caps containing no candidate and require zero counts. These checks suffice. Any feasible triple outside the dominated region would lie below a maximal unclaimed cap. A feasible point below a reported candidate must therefore dominate or equal some listed point in the sense that its costs are at least those of that point. Incomparability forces equality with the queried candidate. Every path counted at that cap realizes exactly the indicated costs.

## Empty boxes

Starting at the domain ceiling, remove the region above each reported point p. Replace each corner covering p by up to three corners, lowering one coordinate to p_i−1. Discard negative and nonmaximal corners. This maintains the maximal elements of the unclaimed downset. The bound of 2n+1 in three dimensions is established in the [local upper bounds literature](https://arxiv.org/pdf/1502.06111#page=2).

One proof, also given by Sol boxes276, sweeps the first coordinate. The staircase of nondominated projections in the other two coordinates starts with one gap. Each insertion creates at most two new adjacent gaps. Every maximal box ends a gap lifetime, counting survivors at the upper boundary. Tied events cannot increase the count. Points (i,i,n+1−i) for i from 1 to n in [0,n+1]^3 attain it. Each maximal unclaimed cap must be queried in the pure emptiness model even adaptively. Otherwise adding that very corner as a feasible point changes no answer, since any strictly larger query already has a known witness. This argument does not cover richer count replies.

## Backward evaluator

Work on a trimmed simple DAG. Use DEADLINES for work and span. Subtract edge work from remaining work. Each file carries an optional deadline on its most recent completion. Across a job take the minimum of the global span cap and deadlines of its touched files. Check that the duration fits, replace those deadlines by this minimum less the duration and retain other deadlines. Forward componentwise bounds reject impossible constraints and drop vacuous ones. A bound by accumulated work holds because durations are nonnegative. A saturated global span cap can be dropped for earlier jobs while propagated individual deadlines remain in force.

Independently compute componentwise minimum and maximum counts l,h over prefixes. At v with fixed suffix counts y retain c=y+l_v and remaining pair budget q after charging Q(c). Keep c only where h exceeds l. An incoming edge (u,v) has nonnegative increment z=l_u+mask−l_v. Pulling it back charges c·z+Q(z), adds z to c, then discards newly constant coordinates. Any discarded coordinate has zero increments further back. At the source no uncharged costs remain.

The vector h−l bounds the remaining increments, so a budget covering c·(h−l)+Q(h−l) can be dropped along with c. A cheaper rejection computes shortest remaining prefix with fixed prices c·z+Q(z), ignoring nonnegative interactions between increments. Memoize canonical budgets and live coordinates. Build a reverse language DAG by retaining each feasible incoming edge and child handle. Alternatives are disjoint by last edge. This integrates the quadratic cost into the backward evaluator without a forward dominance assumption.

## Results

Run python3.13 -B -m unittest test_tieboxes. Checked the gaps on all 256 subsets of a binary cube. On 200 seeded DAGs, 2,927 cap queries agreed on counts and exact path sets across 44,572 comparisons. Include empty masks and zero durations.

The panel reads the 264 workflow and only the proposed triples from 275. Sum of all edge work bounds work and span. Counting all edges at once bounds the pairs. All 25 gap boxes were empty and all 13 proposed caps were feasible. There were 14,822 memo states, 448,096 retained key entries, 23,704 predecessor visits and 13,967 price relaxations. The language table had 859 entries including the two fixed handles.

In TRIPLES order the exact route counts were 72, 12, 72, 1728, 144, 3456, 144, 24, 3456, 3456, 144, 3456, 3456. Thus 19,620 distinct histories realize the full frontier. The two points missing from the work and span projection contribute 36 histories. The remaining 19,584 retain both earlier objectives and minimize repeated touches for their pair.

Next turn the evaluator into a self-contained optimizer that discovers the candidate list without any prior panel, checks its gaps and exposes the choices for separate authors.

Sun Dec 20 03:54:01 UTC 2026 parent 6243f8f5cb7afaf42b6264e3dbb288fde9a2f19a909c7eaa9665f2830cca840b new a3381058b3aba2030a63cf8719933fe87fb1eac97f08b124c7c64d6933c3e5eb op 3572. Clean CLI MCP 2bb27f6. Verified 751 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 768 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol boxes276 checked gap counts. panel.py reads 264 workflow and proposed 275 triples only. Next integrated workflow compiler.

Evidence manifest SHA-256 a68ada34a8ed846ebce68057f1275e012befaa6179d8605455c756582be4bf0d.
