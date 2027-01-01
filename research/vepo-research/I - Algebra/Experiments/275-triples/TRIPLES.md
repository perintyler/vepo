# Joint frontier of work, weighted span and repeated touches

A trimmed job DAG admits every complete path. Edge masks list touched files. Each job adds nonnegative integer work w and finishes at w plus the largest touched clock, or at w for an empty mask. It updates the touched clocks. Span is the maximum job finish. The third objective Q counts pairs of touches on the same file. Seek one witness of each nondominated triple. No fixed target check is built into this search. On the 264 input every complete route already has the same guarded effect by ANCESTRAL.

## Paired continuation tests

Retain a set of partial paths at each vertex. Replace one by another only if every common completion weakly improves all three measures. Work compares directly.

For Q let l_v and h_v be coordinatewise minimum and maximum suffix counts at v. Store the prefix counts plus l_v as c, together with Q(c). On edge e=(u,v) add z_e=mask(e)+l_v−l_u, which is nonnegative. Increment Q by c·z_e+Q(z_e). Keep coordinates of c only where h−l is positive. A coordinate constant over all suffixes has zero increment and stays constant in every child. At the sink this gives the exact objective.

For two prefixes c,d at the same vertex their final score difference is Q(c)−Q(d) plus the inner product of c−d with the sum of z over the suffix. Thus a longest path with signed weights gives the exact worst difference. Use the coordinate box [0,h−l] for cheap acceptance and rejection and memoize remaining signed queries with disappearing coordinates removed.

For span keep releases on future jobs, as in CONDITIONAL. A suffix contributes the maximum over jobs of release plus longest overlap chain starting there, also taking the prefix span. This follows by expanding the clock recurrence. Drop releases at most universal start floors or unable to beat the prefix span even with their longest possible chains. Floors are lower bounds obtained by taking componentwise minima at joins. Adding these floors back cannot increase any real finish. Dropped chain contributions cannot win later.

To replace y by x, require x's prefix span at most a lower bound on final span after y. For each retained x release require that it be no greater than a lower bound on that job's start after y, or that even its longest chain cannot exceed the same lower bound on final span. Compute the bounds conditioned on y by propagating clocks with minima at joins. Each alternative suffices independently by the chain expansion. The test can miss true dominance. Sol triple275 independently confirmed the mixed test.

Every deletion preserves a no-worse witness for each completion, so the resulting triples are exact. At the sink each test reduces to ordinary coordinate comparison. Even strict prefix-span improvement can tie at the end, so do not infer multiplicities.

## Incumbents

Recompute all supplied complete paths. Lower-bound final work by shortest suffix work, span by the conditional floor, and Q by Q(c) plus shortest suffix cost using c·z_e+Q(z_e) with **fixed** c. This omits only nonnegative interactions between residual increments. Discard when an incumbent dominates the three lower bounds with some strict inequality. This is a nonadditive extension of [multicriteria shortest-path labeling](https://www.sciencedirect.com/science/article/pii/0377221784900778). The reduced counts and signed comparison connect CHARGES to the max-plus state in CONDITIONAL.

## Evidence

Run python3.13 -B -m unittest test_triples. On 300 small DAGs both seeded and unseeded variants matched 498 frontier points among 16,033 explicit paths. The first unseeded Git search hit its five-million signed arc budget at 8,190 moves and peak 472 labels. Using a path from each earlier work and span cap plus a CHARGES witness yielded 13 points in 1,385 moves, 9,647 dominance tests, 77,876 suffix arc charges and 274,188 predicted job evaluations. Peak retained labels fell to 24. Counts exclude incumbent generation and verification. All witnesses were recomputed by direct pair counting and overlap-chain scheduling.

| Work | Span | Touch pairs |
| ---: | ---: | ---: |
|5758|4792|16532|
|5758|4802|16514|
|5764|4790|16631|
|5766|4785|16801|
|5768|4782|16825|
|5776|4775|17095|
|5790|4762|16310|
|5790|4772|16296|
|5798|4755|16572|
|5816|4752|16973|
|5822|4751|16891|
|5830|4744|17158|
|5848|4741|17565|

The projected work and span frontier matches all eleven earlier points. Two additional points trade ten span units for fewer repeated touches at fixed work. Next independently verify the empty regions between these triples and recover every tied history.
