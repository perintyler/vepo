# An exponential difference from choosing the central group last

Saved d361a88c04521d12594009694683aefa0fb05cfe1ccb5e5d0cb96d651a6436d3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e5cffeb3c6f085f1d1dfbd2d1c9940cac6cf7b0710558870ba10a7b9993a8a1b. Uniform partition into m triples. Observe only F439 cyclic lane assignments and the fixed preferences and within-preference orders. Keep these assignments and place all three lanes on the full F441 path. Require exact within-transaction disjointness. Write Q for minimum expected additional partner-pool queries. When choosing the center lane after observing the output,

    Q_flex ~ 3·3^m / binom(3m,m) = Θ(√m (4/9)^m).

With a prescribed center B, along multiples of eight,

    Q_fixed ≥ exp(−o(m)) ( (4/9)·3^(1/8) )^m.

On every m, Q_fixed ≤ poly(m)(8/9)^m. This refutes the initial fixed-center prediction. F441's price of two applies without this side information. These are logical query costs with a uniformly random prior, excluding the cost of computing inferences and allowing no post hoc change to the coloring.

## Reuse algorithm

Draw an arc c→r for each displaced site originally preferring c and assigned r. The multigraph is balanced by equal lane counts. Two displaced sites of different preferences cannot be partners. Indeed two losers occur together only in a monochromatic triple. Thus each incoming arc to i gives a lane-i site that cannot partner any displaced site assigned to the arc's source. Sol reuse442 identified the fixed-center sufficient pattern C→A,A→B,C→B,A→C. It provides AB and BC exclusions with different B endpoints. Each transfer occurs if a particular two-against-one triple occurs. In iid uniform preference letters each requisite type has probability 1/9 per triple. Conditioning on balanced totals costs only polynomial factors, giving the stated upper bound via F441 fallback.

With free center suppose every lane has positive displacement count and some count exceeds one. The undirected support is connected. Choose a vertex i meeting both neighbors with at least two incoming arcs. In a triangle use one of maximal count. In a path the middle has incoming from each leaf by balance. If both neighbors send incoming arcs, use one of each with any displaced site in its source lane. Otherwise i has an incoming arc from j and sends to the other neighbor k. Use that incoming site with any displaced site in j, and another incoming site with the site on i→k. This gives both exclusions. If all three counts equal one, at most three triples have repeated preferences. The probability is at most poly(m)(2/9)^m by conditioning as above.

No displacement for preference c means exactly one c in every triple. Its probability p=3^m/binom(3m,m) follows by choosing the c positions. All c members are exchangeable in their assignments to pairs from other lanes. Thus no guaranteed exclusion involves that lane, and at least one probe is needed. With exactly one such lane the other two have opposite transfers giving a certified nonpartner pair. Assign one of them to the center and use one F441 probe with another central site for the isolated lane. With two undisplaced preferences all are undisplaced, probability r=(m!)²/N for N=(3m)!/(6^m m!), at most poly(m)(2/9)^m. Inclusion-exclusion gives probability 3p−2r of any undisplaced preference. The upper and lower bounds match asymptotically.

## Why a fixed center costs more

Take half the triples of type ABC and one eighth each of types AAB, ABB, CCA, CCB. Require the first A and first B in preference order to be in ABC triples, a conditional probability 1/4. Generate C order by independent uniform marks. Require both C marks in every CCB to be below 1/2 and at least one C mark in every CCA to be above 1/2. Probability (3/16)^(m/8). Thus every C displaced to A precedes every C displaced to B.

For every resulting output, each site in lane A can partner each site in lane B in some compatible partition. For two winners, free each from any obligations to precede a same-preference loser by swapping it with its own earliest member held in a rainbow triple. Put both chosen winners together in an ABC triple by permuting singleton roles. For a winner and an opposite displaced C, put the freed winner in the corresponding CCA or CCB singleton role. For two displaced C sites, combine the CCB and CCA triples containing them into CCC and ABC. Use the winning C from CCB as the earliest of the CCC and keep the displaced sites in the prescribed order. Each site's output is unchanged. These exhaust all pairs, because only C displacements enter A and B. Hence no AB exclusion can be certified.

Under iid letters the probability of the specified type is the multinomial coefficient times (6/27)^(m/2)(3/27)^(m/2). The type already has balanced totals. Stirling or the [method of types](https://iest2.ie.cuhk.edu.hk/~whyeung/post/manuscript/06_SAEP/method%20of%20types.pdf) gives the lower base above after including order restrictions. The exact fixed-center rate is open.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Exhaustive union of possible partner edges by output through m=4. Of 15400 partitions at m=4, 2616 need information with center B that can be avoided by moving the center. Small all-one displacements are a genuine exception. 212604 units including replay. Inference unknown. Next implement the constructive reuse rule and test it against an oracle over all small output classes.
