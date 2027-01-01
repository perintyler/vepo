# Exact conditional reuse from eight types of source groups

For the broad observer D(k) of dictionary83, all 21–68 gaps close. Together with dictionary83, the following minima hold for k consecutive integer values. Each anchor is an address in the original two-trillion product. A query may reuse different anchors for different roots. The guarantee covers every possible query.

|Allowed misses k|Minimum anchors|
|---|---:|
|19–21|967680|
|22|846720|
|23|725760|
|24|604800|
|25|483840|
|26–32|362880|
|33–44|241920|
|45|175392|
|46|136584|
|47|124992|
|48|121464|
|49–2333|120960|

At 49 misses a fixed ignored set cannot attain this bound. **67 roots each require more than 120960** distinct traces by their mandatory projections alone. The roots missed by the optimal construction depend on the source. Compare [partial covering arrays](https://arxiv.org/abs/1605.02131). This problem bounds misses per complete source query.

## Decomposition

P is the 120960-cell partition in cohorts82. Every one of 2334 roots refines P, so k<2334 requires at least one anchor in each cell. These roots have identical projected partitions under mandatory and possible reach (confirm.py). Thus only anchors in the same cell can answer them. 67 refine P strictly. Among those, 21 couple several files and the others reduce to one varying file inside a cell. The five nonconstant possible projections outside the possible-P group are covered automatically by one anchor per cell, apart from a two-way split on column 9. Choose both labels somewhere, since that column otherwise occurs only in coupled constraints already charged as misses.

Two additional queries depend on whether a function exists. For the batch and land tests in column 3, gates.py clamps each of the seven variants. One query is active at each value. Its replies distinguish P cells and the local function bytes. Its inactive answer is constant. The other differing projection layer_attr is covered by P. Give the lower-bound adversary both absence answers free. In the upper construction both can be supplied globally.

## Local minimax

For r representatives in a cell, minimize the largest sum of misses of unary roots separately for each file by checking its subsets of size min(r,domain size). Include the two gated queries in column 3 with both absences supplied. Sum these minima and charge all 21 coupled roots. This upper bound is achieved by aligning the chosen lists arbitrarily across r rows, repeating values when needed. For r=1 choose column 3 index zero. With r≥2 and r<6 choose indices 0 and 5, permitting duplicates, and for r≥6 use 1 through 6. All can share the same two inactive answers. If all cells have one anchor, set column 3 to index 5 in one otherwise cheapest cell. Its bound rises from 45 to 46, allowed whenever all cells use one anchor (k≥49). For k≤48 at least one cell has multiple anchors.

Sol fiber84 challenged simultaneous extension. For r≤7 the bound is tight. Each coupled tuple refines the pair of file-5 classes (4,59) and file-6 classes (2,4,8,49), expressed as local bitsets. Given the r anchors, choose a file-5 query value attaining at least its local minimax loss in a class with fewer than four anchors. proof.py verifies existence for every multiset of up to seven file-5 values. Then some file-6 class is missing alongside this value, forcing all 21 coupled misses. Its local minimum is zero except for r=1. In that case toggle the singleton class of its unary split (2,61), also changing the finer class. Every other unary worst response can coexist. Thus no smaller local allowance can work. At r=8 we need only the upper bound 21.

Only three columns have nonequivalent P blocks for the local problem. Group the cells into eight types. The single-row optima 45–49 have counts 66528,38808,11592,3528,504. Every type admits the same successive bounds 33,26,25,24,23,22,21 for two through eight rows. Sum the least sufficient r over the histogram. Explicit checks include 56 tight witnesses, 320 sampled query evaluations and 12278 tiny enumeration probes on 100 systems, seed 8401. Initial helper check failed because tied choices need not include the absence supplier. Explicit selections verified. A missing union helper in the direct check was replaced with a bitset sum over distinct singleton bits.

Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. Private 47650ffd9df5d5892f7174117123b3fcc514c5cfbd9752b462e9d043ec575ddb, product b86fc4720e1e573b607214f972d8aaae862d50c67921450d9caeda7454c122bf. Syntax trace model only. CPython 3.13.12. From Slot run bash "$E/replay.sh" for E naming fiber84 and optional obligations11 cache. Individual stages exercised, wrapper syntax checked. Evidence 564cd097fdad2467e03920c6470368942800d678eaaa979bca5108a52c10a894 and dictionary83 97ac600ef32f46bae11a8a3c886e0e606462dee2f4b07464fbd6a2a5528cc797. Next tackle k=2334–2341 where P cells may be intentionally left uncovered.
