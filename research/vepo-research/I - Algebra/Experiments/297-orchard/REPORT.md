# Every pinned parallel profile has a directory-only witness

Assume three rounds and a collection of plans priced by triples (a,b,e) with a≥b≥e, as in GROVE. Charge maximum of the first two coordinates as worst work and e as empty work. POOLED repeats e as a fourth coordinate. The question is whether dropping one plan changes any price under independent continuations. TOTALGATE can use arbitrary total Boolean tasks. Here even very simple directory tests separate the entire pinned set.

## Uniform star contexts

Choose m fresh top-level components each with t≥1 terminal children. Each has exactly three Pareto alternatives. Subtract (t+1,t+1,1) for readability.

| Policy | First | Second | Empty |
|---|---:|---:|---:|
| Count root in second batch | 0 | 1 | 0 |
| Count root in first batch | 1 | −t | 0 |
| Direct checks | 0 | 0 | t |

To see completeness, with no early root count, the successful all-zero answers to direct checks are also consistent with a sole spare file immediately under the root. Once a root count of one is observed the remaining tests are mandatory on that host. With no root count the checks are all mandatory even on empty. Thus testing the root first costs at least t+2 on the first coordinate. Delaying it to the second costs at least t+2 on the second coordinate. One can verify the triples with CANOPY. Their addition is the [Pareto sum operation](https://arxiv.org/abs/2409.10232).

For arbitrary budgets, after subtracting the offsets, a rival first spends as much first-coordinate slack as possible on early root counts. Each reduces the second coordinate by t+1. Spend any empty slack on direct groups, each reducing the second coordinate by one at cost t. These choices are optimal by exchange because all groups have identical prices.

## Exact minimum against a set of rivals

It suffices to try the distinguished point p=(a,b,e) with only delayed groups, m≤a−b, targeting normalized budgets (a,e). Indeed, suppose an arbitrary separating assignment uses j early, l direct and s delayed groups. Keep only min(s,a−b) delayed groups. A rival fitting the reduced test can append the same early and direct groups plus the omitted delayed ones. Its normalized first cost is at most a+j. Its second is at most a+max(0,s−a+b)−jt, bounded by the original worst max(a+j,b+s−jt). Its empty cost is at most e+lt. Thus it would also fit the original test.

For each t, a rival (x,y,z) is harmless if x>a or z>e. Every other rival must be excluded by taking

    m > a−y + (t+1)(a−x) + floor((e−z)/t).

This is the greedy allocation above, since y≤x≤a ensures that exhausting all groups on early or direct tests always suffices for the rival. Choose the smallest nonnegative m satisfying all inequalities. If m>a−b this width cannot work. Beyond t=e the floor terms vanish and each threshold is nondecreasing. Scanning through e+1 is enough. minimum minimizes m times t, then m. feasible checks budgets directly. Witness.paths yields target bytes, with the caller responsible for choosing an unused top-level namespace. No assertion of minimum size across heterogeneous or deeper contexts.

## Results

Run python3.13 -B -m unittest test_orchard. Literal sums matched 490 independent budget checks and 200 minimum searches using 6,162 context trials. On the 89 three-round points for Git d6036f206787580a4b0f6d8548b43e1579589ecf, all 89 have separating tests. Three require no context. The minimum added file counts across this family have median 405 and maximum 20,020. The median number of added roots is 355. Thus replacing the full set by only its three standalone outcomes can lose opportunities even when all later clients are directory validators. This conclusion concerns discarding points from the set of available designated transcripts. It does not require storing them literally.

For example (499,197,169) wins uniquely with 302 directories of 55 files each under worst 17,411 and designated 471. The panel used frozen GROVE vectors, computed all competitors' best responses, and generated unique paths. This refutes the predicted compression for this instance. It leaves open a universal characterization for directory-only continuations. Sol orchard297 independently examined the more general reduction.

Sun Dec 20 05:28:08 UTC 2026 parent 0278cdfadff54a1b1955d01fb73eb53b2a93026dc8cce8cefaf20216d15cbfa2 new 2db1100a0eb7cd466ea28ac886b4303c3f161c4c43478f8b12c5f987c9185cf4 op 3603. Clean CLI MCP 2bb27f6. Verified 814 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 811 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol orchard297 challenged more general context sufficiency. Next executable verification of every profile.

Evidence manifest SHA-256 da4ff8a17cebc72068815f4ab51532396ab0baa0c15a1b1f94934fee3a7411b0.
