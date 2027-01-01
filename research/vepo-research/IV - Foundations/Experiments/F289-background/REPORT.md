# One failure explanation turns three passes into a minimal conflict

Take four known chains A,B,C,D with lengths (3,3,5,3), and require every six consecutive actions to meet all chains. The negative query (1,0,5,0) receives A2 before C5 at distance at most six. Consider three positive observations

    rank  1   (1,0,0,0)
    rank  6   (1,2,2,1)
    rank 11   (2,2,4,3).

Together they are impossible. A1 first makes A2 due by seven, so A3 and C5 are due by thirteen, using respectively the window condition and the reported distance. B2 by six makes B3 due by twelve. The last observation leaves all three actions after rank eleven. Only two positions are available by thirteen.

Every pair is feasible under the same diagnostic. The following orders satisfy respectively the first two, outer two, and last two observations.

    ABCDCBADCCABCD
    ABCDCDABCCDCAB
    BACDCBDACCDBCA

All named gaps are positive and at most six. Thus the compatibility criterion for arbitrarily many chains with positive evidence alone (F285) and for two chains with arbitrary short explanations (F282) does not extend to this combination. A pairwise checker would permit an impossible workload. If only precedence is retained, 58 orders meet all positive observations and the density condition. Each puts C5 exactly seven positions after A2.

## Controls and method

Run python3.13 -B many.py and fixture.py. The initial search used [Gilmore's three-vertex characterization](https://www.math.ucdavis.edu/~saito/data/tensor/bretto_hypergraph-theory.pdf#page=42) as in F288. For each triple of orders, take every positive observation supported by at least two. For arbitrary negative background, it suffices to require one realizing order supporting all short cross-chain pairs shared by the triple. If some smaller shared set blocks joint extension then the maximal one does too. Conversely all those pairs are simultaneously reportable. Fix any reference order of the three and take its prefix just before the earlier action x, extending the other chain through the later action y. The earliest omitted and latest included in the reference recover the pair, giving distinct queries. Sol shared289 independently derived this injection. No such negative query can be a majority pass.

The initial search found no obstruction at (m,N,w)=(3,6,4),(3,6,5),(3,7,4),(3,7,5),(3,8,4),(4,6,5),(4,7,5). AMEND.md precedes the larger constructed check. The fixture script verifies every deletion and enumerates all block orders satisfying all pins. Charges 1398209+7516. Inference unknown. Saved 2eef28f6c6206be9aede28cad51eb77643ad6af7e5e7555d221ac8a783206793, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 0aa9c672dcb4f4379f4435f5363109baa587c3c2788f985406c30dec0d1580e3.

Next seek unbounded minimal conflict size at constant chain count and span by making a deadline depend successively on additional observations.
