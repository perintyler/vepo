# Which waits are worth paying for?

Use the paired checks and writes of SYNCPRICE.md. Charge a nonnegative cost c(i,j) when write i must wait for check j. For each write subset X, a dispatcher must choose a mask K with

    X ⊆ K ⊆ ⋃_{i in X} R_i.

The minimal cut with exactly these first writes proves necessity by LIBRARY. The same mask works with more checks or later changes. We minimize the sum of costs of ordered pairs.

## Lattice representation for mergeable reports

With at most B union-compatible reports the exact design problem is to choose a finite lattice of at most B elements and assign each file two elements p_i, q_i with p_i not below q_i. Pay c(i,j) exactly when p_i is not below q_j.

Indeed take the image of the tag map. It has joins and a bottom, hence meets by joining all common lower bounds. Let p_i be the tag of the principal write ideal, q_i that of the largest ideal missing check i. The threshold argument of UNIONS.md forces the diagonal and only charges existing waits. Conversely send the join of p_i for completed writes. The bypass mask consists of j for which that join is not below q_j. These are exactly the checks in the union of the selected rows. The join of no writes is bottom.

Shrink p_i or enlarge q_i whenever possible while preserving its diagonal violation. No cost increases. With B=4 a chain gives three consecutive threshold pairs, so each level waits on its own and all lower levels. The four-element diamond gives two opposite atom pairs, hence two independent blocks. Smaller chains are covered by unused levels. This proves completeness for mergeable reports. Three writes with unit cost only for i<j can achieve zero by increasing levels, while two blocks pay at least one.

## All static dispatchers at two bits

The empty and full masks are forced. Call the other two A,B, padding with duplicates if necessary. The following six types describe every feasible relation up to removing unnecessary waits.

| type | meaning | checks required |
| --- | --- | --- |
| X | A only | A and U |
| Y | B only | B and V |
| P | both, chooses A alone on a singleton | A |
| Q | both, chooses B alone on a singleton | B |
| U | neither, supplied by all X rows | all |
| V | neither, supplied by all Y rows | all |

Every X row contains A by its singleton, every Y row contains B. Rows of intersection members contain at least one of the two masks. An outside member must require everything. For any x in X and y in Y, the pair can only use full. Thus each outside check belongs to every X row or every Y row, since otherwise two rows could together miss it. Assign it to U or V accordingly, including vacuous cases. Conversely use full if any outside write or both exclusive types occur. Use the corresponding mask for one exclusive type. For intersection-only writes any participating row supplies a mask containing them all. This proves both directions.

A smallest separation has rows acd, bc, ac, abcd on a,b,c,d. Use A=ac and B=bc. A two-block assignment would need b alone because it has no mutual neighbor. The remaining c,d cannot share a block. No levels work since neither direction connects a,b. Through three vertices, if A and B are nested their successive differences give levels. If they cover everything singleton assignments give two blocks. Otherwise the two exclusive types and one outside file exhaust three vertices and the outside file can join one exclusive block. These cases prove minimality.

For symmetric costs two blocks always attain the static optimum. Color X and Y oppositely, then color every other vertex independently with a fair bit. The only pairs with no direction required are X against Y. Every pair involving a random color costs one direction in expectation in the block design, at most its template cost. Same-type exclusive pairs already pay both directions. The diagonal stays fixed. Some coloring is therefore at least as good. With unit symmetric weights on graph edges this minimizes uncut edges, giving NP-hardness by [Simple Max Cut, Garey, Johnson and Stockmeyer](https://www.acs.uwinnipeg.ca/ychen2/journalpapers/Garey-Johnson-2maxsat.pdf).

## Implementation and limits

asymmetric.optimize scans vertices in supplied order. Charge each interaction at its last endpoint. Keep only a cheapest prefix for each assignment on processed vertices with a future interaction. This is exact because forgotten variables no longer affect future costs. The number of states is bounded by the template size raised to the maximum number of live vertices. The prototype copies witness tuples, and raises OverflowError at a transition cap. Run python3.13 -B -m unittest test_asymmetric.

Checked all 4,165 reflexive relations through four files against unrestricted mask families and all allowed row subrelations with at most four distinct unions. Exactly 24 admit static alone, all at size four. Verified every template coloring on these sizes for all write subsets, plus 200 seeded optimum comparisons.

For d6036f206787580a4b0f6d8548b43e1579589ecf use the 432 independent file histories of SYNCPRICE. Order by first commit position t then path bytes. Only index distances one and two carry cost. Charge 1+max(0,t_j−t_i) per directed wait, a synthetic penalty for awaiting a later introduction. The symmetric control sums both directional weights.

| weights | design | charged cost | all required pairs | transitions |
| --- | --- | ---: | ---: | ---: |
| directed | two blocks | 505 | 93,344 | 3,446 |
| directed | mergeable | 505 | 93,344 | 15,068 |
| directed | static | 504 | 93,767 | 92,922 |
| symmetric | each optimum | 1,010 | 93,344 | as above |

Checked six recovery compositions per design per weighting. The single unit saved by static dispatch comes with 423 more required pairs in the returned solutions. Counts include free dependencies. The costs do not measure elapsed time or actual developer waiting.

Sat Dec 19 22:09:44 UTC 2026 parent fd10cbefce702b8d257a21f76b1804316d3eafec16c7de19ea904305d04aa943 new ebdab9518de360e5540c64cb216001f70e99a9534b4fdf0b808c809784d420b5 op 3409. Clean CLI MCP 2bb27f6. Verified 457 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 475 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol asymmetric_review independently produced the four-file counterexample and minimality proof. Next test higher-bit symmetric optimality.

Evidence manifest SHA-256 c400657f609914a089be9f2e8e6ca48888895d4386096cd1d473b24b4307fb93.
