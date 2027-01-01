# Independent verification, December 19, 2026

Five fixed labels suffice for the marked-transition rule. The exhaustive checker in [independent.py](independent.py) uses five columns, one per label, with an incidence bit for each of zero to three live intervals. Every live row has two incident columns. The order of live rows is retained, and sorting column incidence masks removes arbitrary label names.

For each ordered live width the checker enumerates every choice of surviving rows, next width, and mark among the retiring and starting rows. In the next width, the surviving rows appear first in their previous relative order, followed by the starting rows in a fixed order. To test a pair of configurations the checker attempts a bijection between their columns. It matches incidence on the surviving rows and applies the mark rule to each pair of columns that has both a retiring and a starting incidence. Equal columns need only be tried once at each step of the bijection. Column names can be permuted throughout a partial labeling, so any accepted bijection can extend a partial labeling represented by the old configuration without changing its previous decisions.

The reachability state is the set of configurations possible after the same transition sequence. Starting at the empty width, each legal move takes the union of all the configuration successors under that move. This computes the possible configurations for every finite prefix by induction on its length. Exhausting the reachable sets without reaching an empty set proves the existence of a labeling for each finite trace. Every transition can be encoded by choosing surviving rows and ordering new rows when they start. The resulting label pair on each surviving row remains fixed throughout its interval.

Run `python3 independent.py` from this directory. Both checks executed sequentially. A timed run took 0.15 seconds elapsed and 0.13 seconds of user CPU time.

| Labels | Configurations by width | Reachable sets discovered | Moves tested | Configuration images | Column checks |
| --- | --- | ---: | ---: | ---: | ---: |
| 5 | 1, 1, 3, 15 | 58 | 3,020 | 930 | 204,718 |
| 4 | 1, 1, 3, 12 | 14 before first failure | 247 before first failure | 765 | 49,509 |

A configuration image is one precomputed successor set for a given move and source configuration. A column check is one attempted pairing in the bijection search. The checker provides no competitive cost bound beyond counting the two appearances of each interval.

## Capacity at cuts

At any cut within a revision, each retained interval is either a surviving interval or an interval retired or started at that revision. Thus each subplan's occupancy is contained in its selected union of the two neighboring live sets. A label using only one side of the changes lies in that side's live set together with its selected survivors. For a mixed label, use the live set on the side of the mark as the reference. The label omits at least that one marked row and adds exactly one row from the other side. The added row weighs at most as much as the mark. Both the row limit and the byte limit therefore hold for the union and every cut contained in it.

## Four-label obstruction

Take capacity 20 bytes and interval weights A = 14, B = 8, C = 12, D = 11, E = 14. Use the following ordered requests, where an interval covers consecutive requests for the same identity.

| Revision | Ordered requests | Live intervals after revision |
| --- | --- | --- |
| 0 | A | A |
| 1 | B, C, A | B, C |
| 2 | D, C | B, D |
| 3 | E, B, D | E |
| 4 | E | empty |

Each identity is requested at most once per revision. The live sets after revisions weigh 14, 20, 19, 14, and 0 bytes. At the cut after C in revision 1, A overlaps both B and C. At the cut after D in revision 2, C overlaps D. At the cut after E in revision 3, E overlaps both B and D. Each of those five pairs exceeds 20 bytes and hence cannot share a label. They form the cycle A–B–E–D–C–A. With four labels, two disjoint pairs must be complements, so following the odd cycle requires a pair to equal its own complement. The marks at the three inner transitions are A, C, and E, respectively. The example therefore obstructs four labels even when only actual capacity at cuts is required.
