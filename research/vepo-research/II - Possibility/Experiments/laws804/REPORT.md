# Recovering every affine law of the signed optima

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. marginals803 ec04f7e15cc9ec1d8e076d30aae5c3574a57bb300657de84d8280f9aafe81667. Serial direct runs from Slot, bash "$E/replay.sh". Same price and panel. This is a form of [affine program analysis](https://www.uni-muenster.de/imperia/md/content/informatik/agmueller-olm/publications/affinetrtrier.pdf) specialized to distinct optimal outputs, followed by an independent count of the Boolean points in the resulting affine space.

First keep precisely the alternatives and degree splits that attain each local minimum and are reachable from the queried root through such alternatives. Every derivation in this restricted DAG is optimal. For every reachable state choose one representative from its first alternative. Emit each alternative representative minus the chosen representative, as a sparse signed vector on the positive masks. A product adds child vectors since supports are disjoint. A free tied power emits one toggle per free factor. At a fixed intermediate cardinality emit exchanges between a selected and unselected item along a spanning tree across that cut. These span every feasible exchange since any two same-size selections differ by a sequence of exchanges and tree paths telescope. Translate all differences to original occurrences including complement signs.

Every emitted difference can be embedded in the root with siblings fixed. Conversely every root difference is in the span by expanding through a first-alternative representative at each visited state. Sol independently identified the need for global coordinates and absence of later filters. Thus one pooled basis suffices. Compute rational equations from its annihilator, taking the root representative for the constants and fixing every unvarying bit. Count satisfying Boolean assignments by grouping identical equation columns, charging binomial multiplicities for each chosen cardinality and discarding residual right-hand sides outside remaining per-row intervals. This can be exponential on heterogeneous columns or many equations. Since every real optimum satisfies all equations, matching cardinality certifies equality of sets. A dimension d gives at most 2^d Boolean points by projecting onto d independent coordinates. The one-hot triple has dimension two and only three points. An implication or three-bit even parity already has full affine span without filling its cube.

Initial nullspace arithmetic failed two exhaustive tests when a cleared denominator had scaled the distinguished free variable. See AMEND.md, prior804.py and tiny.err. Carrying that factor and checking dot products fixed both. On 402 small grids and targeted power cases the equations from actual exhaustive winners agree with those from the reachable differences and the point counts match enumeration.

## Panel result

Affine laws alone exactly reconstruct **19 of 26** optimal sets, including 407547328004096 ties in 16→0 case 7. Dimension alone is tight in five. In double, 82 optional labels have dimension 77. Three equalities of flags, one complementary pair and one weighted balance leave 22280348963087017377792 points for 17697865843019474796544 winners, 25.89% surplus. In greedy, dimension 76 on 83 labels, six equalities and one weighted balance leave 1800834276829005938688 points for 1551819110732672237568 winners, 16.05% surplus. Other misses are 16→8 case 7 and 8→0 cases 0–3.

Of 1808430 demanded states across the panel, 20016 are reached through optimal choices, with 22828 explicit arcs plus grouped alternatives. The independent hull counts insert 1599 residual states in total after grouping free and identical columns. These counts exclude the search and affine discovery work, which is charged separately. Each root representative attains the optimum cost by construction and checked pricing. No new physical verification in this study. A signed synthetic price on these constructed families could favor simple ties. Next test all binary projections alongside the equations.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence 6627652a855141e8562dc01c7300368a6f53859c03e6748bb829e8f2a9116b1e.
