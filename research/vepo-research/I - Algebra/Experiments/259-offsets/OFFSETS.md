# Exact optimization by pulling back weighted demands

An alternative to carrying a frontier of candidate histories is to compile the objective into queries on prefixes. The same query can have many callers with different absolute times. Here a query returns the exact least objective value **for every work budget simultaneously**. There is no incumbent portfolio and no separate multi-label dominance test.

## Recurrence

Use the OPSPAN timing model on a topologically numbered DAG from −1 to its last vertex. All source-sink paths compete. For semantic constraints first restrict the path graph, for example by REMAP. Prefix coordinates t are the latest file finishes, running height H and a fixed zero. At v a demand d asks for

    min over prefixes to v of work ≤ B   max_i (t_i + d_i).

Omitted terms have offset minus infinity. Infeasible budgets give plus infinity. Store the resulting nonincreasing staircase as in STAIRS. The root demand at the sink is H with offset zero. Its breakpoints are the exact nondominated work and span values.

For an incoming job of duration w and mask M, untouched terms remain, including the old height term. Let x be the maximum offset on M and H. Replace all terms on M by the common offset x+w on M, since each new file finish is the previous maximum on M plus w and new height takes the max of old height and this finish. For an empty M the job contributes the constant x+w. Ignore missing terms. A file offset at most the retained height offset is redundant. Recurse at the predecessor, shift budget thresholds by w, and take pointwise minima across arcs. This is backward substitution in a [max-plus linear system](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3) with independent budget shifts. At the origin all coordinates are zero.

## Factoring queries

Compute lower and upper bounds on every prefix coordinate by a forward pass using componentwise minima and maxima at joins. These encompass all prefixes, regardless of budget. For each query let b be the maximum of its explicit constant and each lower bound plus its offset. Erase terms whose upper bound plus offset is at most b. Subtract the largest surviving offset s from every remaining term. Memoize only this residual at the vertex. The caller restores s by addition, then takes maximum with b. Both operations commute with minimum over prefixes. The empty residual returns b starting at the cheapest prefix budget. This handles tied erased terms without needing to retain a witness coordinate. Infeasible budgets remain infeasible. Sol offset259_review checked normalization, the constant case and the height simplification.

The algorithm is exact by induction in topological order since each incoming arc substitutes exactly and the factorization preserves every caller's objective. The number of residuals and curve lengths need not be small. The implementation caps retained terms, queries, arc visits and curve inputs, and assumes a graph shallow enough for Python recursion. It returns values only.

## Evidence

Run python3.13 -B -m unittest test_offsets. The OPSPAN graph and duration family with all paths eligible produced 4,764 instances, 58,010 paths and 317 instances with multiple optimal tradeoffs. All four combinations of clipping and translation matched exhaustive enumeration.

At d6036f206787580a4b0f6d8548b43e1579589ecf the union and intersection of touched files across all complete routes equal the first-parent support of 432 names. This makes every route eligible for the ANCESTRAL guarded observer. The expected eleven values from CONDITIONAL are used only in a postcondition. The backward pass recovered all of them with 18,141 distinct queries, 24,539 incoming edge visits, 369,407 retained terms, 310,090 curve merge inputs and 6,392 cache hits. This excludes initial bounds, sorting and graph extraction. The implementation with clipping alone reached the 60,001st query. Translation alone exceeded two million retained terms after 4,933 attempted keys. Both controls therefore failed within the stated allowances. The counts are not timings.

Next recover executable routes from shared residuals and compare costs on the two equivalent 19-label representations from ENRICH.
