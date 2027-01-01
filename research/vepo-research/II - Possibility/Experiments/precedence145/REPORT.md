# Lifting cache misses through the lexical preorder

Contract endpoint read masks to the finest groups of integrity144, preserve prerequisite order and charge only completed batches. An ideal is a set containing all prerequisites of each member. On ideals, meeting an old mask A is equivalent to meeting its upward closure. If a later file is present, so are its prerequisites. Containing a new mask B is equivalent to containing its downward closure by the same argument. Thus the entire cache model admits a second submodular extension to arbitrary masks, one with stronger cut bounds off the feasible lattice. No penalties needed. The lifted lower bound applies to every feasible order, and an attaining feasible order proves optimal peak.

|Pair|Finest groups|Unlifted core plus packing|Lifted core plus packing|Feasible insertion peak|
|---|---:|---:|---:|---:|
|021|77|1794|2360|2360|
|402|31|1230|1411|1411|
|513|36|863|1220|1220|
|604|39|845|1410|1410|
|615|35|813|1295|1295|
|144|27|367|471|471|
|192|22|73|74|81|

All sixteen use the lexically constrained problem, distinct from combined143. Thirteen insertion peaks certified via lifted direct-core peeling with disjoint paths. The exceptions are 126,222,192. In contrast, the top pivot legality test with explicit hard penalties excludes lower peaks on only 150,174,198,168,240. It reached the root limit on 021. Insertion starts at the better of forward and reverse feasible greedy and selects the best strict lexicographic improvement for up to 80 steps. Adding a synthetic root of weight exceeding any legal peak with old support {j} and new support {j} plus immediate predecessors charges precisely a violation by j. Thus greedy stays feasible and invalid neighbors never improve. Evaluated original file-mask costs of every reported incumbent. Ignoring precedence and optimizing group costs directly produced only three immediately legal certified orders. Earlier optima for single-file schedules are not directly comparable to atomic batch costs.

Subset recurrences on up to 180000 ideals confirmed seven exact constrained pairs. 126 has peak 71 and minimum total 529 in six ways, beating insertion peak 76 despite insertion's smaller sum 457. On 222 peak 31 and total 108 beat 32 and 115. On 168 insertion achieved peak 211 but total 518 vs minimum 511. Optimizing total without the peak constraint using [precedence scheduling](https://arxiv.org/abs/1607.07598) ideas and a large finite penalty hits weight or width caps for nine cases. 120 illustrates the conflict with 577 and 1897 unrestricted vs 576 and 1914 constrained. First diagnostic stopped at penalty cap, retained and rerun with explicit skips.

Sol precedence145 gave a short proof for totals on ideals. Subtract a cardinality chord and split at a minimizing ideal S. Stable partition by S. Matched by the step's element, a prefix P becomes P intersect S or P union S. Neither has greater residual by submodularity and minimality. The sum of chord values is fixed. A nonzero chord need not preserve peak. See REVIEW.md.

Private c9ab49c6815d1520402d184f59ef91b68f58f78c2a3af75c8e7a839b2c75d195, exact controls as combined143 and integrity144. CPython 3.13.12. From Slot bash "$E/replay.sh" with E pointing at precedence145. Stages exercised separately and wrapper syntax checked. Evidence 822a10d74a3985f13b383f75742c25ae64973172ac166603165373c797cd48f5. Next combine tight boundaries with precedence to obtain exact constrained minima, including 192.
