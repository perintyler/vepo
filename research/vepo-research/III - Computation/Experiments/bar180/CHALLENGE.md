# A hard extra-file cap defeats universal online optimality

2026-12-19T20:17:51Z. Paper only. Inference cost unknown.

A nine-row tree-or-cycle instance refutes the universal claim for s=1. Every mask admits a pointwise optimal order and that order can be embedded in a policy that is correct and cap-admissible on every mask. No single policy attains all the pointwise values. The example uses three disjoint seed rows and three two-row paths. Global minimality in row count remains open.

## Instance and accounting

Use portals A, B and C, each with a private leaf. Give all six vertices singleton price 10. The three portal–leaf rows have packed discounts 10, 9 and 8 respectively. Join A to B by two internally disjoint length-two paths whose intermediate vertices have singleton prices 1 and 6. Join A to C by a length-two path whose intermediate vertex has singleton price 4. All six path rows have packed discount zero. A packed price equals the sum of its endpoint prices minus its discount. All prices satisfy the root179 bounds.

On an execution, a seed is a live row with both endpoints unseen. Correctness on full support requires acquiring both endpoints there, and acquiring the unseen endpoint of any live row with just one unseen endpoint. As in root179, after removing redundant requests the productive rows form a forest on the live incident vertices, with one seed per tree. Every live row returns at least one file, and each seed returns one additional file. Thus L+c+1 permits at most c+1 seeds. Relative to the fixed singleton baseline, minimize bytes by maximizing the sum of productive row weights (the lower endpoint prices) and packed seed discounts. Removing redundant requests gives an upper bound on the savings of any execution with the same productive rows and seeds.

The live masks below are forests. When exactly one path completes, two portals are joined and the third is separate, so c=2. Every optimum seeds all three portal–leaf rows. Cutting one path row to separate the two seeds costs its weight, at most 6. This is feasible by visiting the three seed rows then growing both sides toward the cut. Any execution missing a designated seed loses at least 8 in discounts, even if it retains all ordinary row weight. When no path completes, c=3 and each portal–leaf row must be a seed for optimality. A single live row on any incomplete path is a dangling edge and does not affect these comparisons.

When one A–B path and the A–C path complete, c=1. Write q for the intermediate price on the complete A–B path. With two designated seeds, the best execution deletes a minimum-weight row on the path between their portals and retains all other ordinary weight. The cut gives two trees, which can be visited from their designated seeds. After subtracting the total ordinary weight from the savings, the resulting scores are

| Seed pair | Score |
| --- | --- |
| A and B | 19 − q |
| A and C | 18 − 4 |
| B and C | 17 − min(q, 4) |

An execution with fewer than two designated seeds scores at most 10. For q=1 the unique optimal pair is A and B, with score 18. For q=6 it is A and C, with score 14.

## Indistinguishability

Fix a deterministic policy. Answer each portal–leaf row live and the first queried row of each two-row path live. Stop at the first of these events.

1. A first path query would acquire a portal whose designated seed has not been acquired. Answer live and make every path incomplete. This query prevents that designated seed, which every optimum on the completed mask requires. An action omitting the unseen portal would violate full-support correctness.
2. The second row of a path is about to be queried. Answer live and make only this path complete. Before this event there have been fewer than two designated seeds. The portal touched by the first row must already have had its designated seed, by event 1. The second row therefore reaches the opposite, still unseen portal and prevents its designated seed. Every optimum requires all three designated seeds.
3. The policy acquires its second designated seed. Complete the A–C path and exactly one A–B path. If the acquired pair is A and B, choose q=6. Otherwise choose q=1. No path has yet had both rows queried, so the completion is consistent with all replies. Both seeds are irrevocable and the realized cap forbids a third seed. The scores show the selected pair is suboptimal.

For events 1 and 2, an unseen portal is acquired as soon as its path row returns live. Its later portal–leaf row can acquire the leaf but cannot earn the packed discount. In event 2, any earlier acquisition of that opposite portal through a first path row would already have triggered event 1 unless its designated seed had been acquired. Any correct policy must visit every row, so it encounters a stopping event. The construction chooses a fixed mask consistent with its history. A randomized policy with almost-sure simultaneous guarantees would also fail. The finite set of masks would give a probability-one set of tapes that work on every mask, and fixing any such tape gives an impossible deterministic policy.

## Pointwise orders and admissible policies

For each fixed mask, a feasible optimum exists by finiteness and by the existence of a traversal with one seed per live component. A fixed permutation realizing that optimum need not respect the cap on other masks. It can nevertheless be followed as long as its answers match the target mask and completed online on any divergence by using the cap-preserving fallback below. The fallback also explains why this particular example does not depend on that stronger extension property: the lower bound challenges the policy before its irreversible action, even if it has advance knowledge of the complete graph.

Allow up to two initial seeds, then exhaust rows with one reached endpoint before starting each further seed. At a subsequent seed, all rows crossing from the reached set to the unreached set have already returned dead. Thus each subsequent seed belongs to a new realized live component. The two initial seeds consume at most one extra file beyond the realized component count, including on histories that diverge from the target. Use cheapest singleton queries for rows with both endpoints reached.

To realize a target optimum, fix its productive forest in advance. If one target component contains two seeds, start with those two designated rows, then extend along that component's productive forest before probing other frontier rows. If every component contains one seed, start with one designated row. Repeat with each remaining target component. On the target, all remaining productive rows in a started component can be visited as frontier rows, and other frontier rows at the end of that component's exploration return dead. Continue by the cap-preserving rule on any deviating history. The target gets exactly the intended forest and the policy remains correct on every mask.
