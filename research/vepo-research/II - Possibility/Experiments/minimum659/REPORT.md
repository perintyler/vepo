# Exact minimum grounding subsets and every tie

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. With the original laws, guards and core656 grounding clauses fixed as in positive658, preserve all positive caller-request feasibility answers of the full theory. Select the fewest additional individual CNF clauses from the remaining grounding rows. No requirement on exact-negative caller patterns, every source image or compilation behavior. An accepted request may need a different hidden realization after adding omitted clauses.

| Interval | Available | Sufficient before | Minimum | Common to every minimum | Number of minima |
|---|---:|---:|---:|---:|---:|
| 16→8 | 702 | 35 | 27 | 24 | 12 |
| 16→0 | 1125 | 36 | 25 | 19 | 160 |

The result is a projected [equivalent subset](https://arxiv.org/abs/cs/0211031) problem. As in [minimal hitting sets](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf), a lost request with an enabling model implies a necessary hit among the optional constraints that it violates. Sol supplied the control where a request x AND y can be forbidden equally by NOT x or NOT y. Having a private witness inside one candidate alone does not imply global necessity.

## Lower bounds

A model of the base fulfilling a full-forbidden request imposes a cut. Every correct subset must include at least one optional law false in that model. Conversely, hitting every such cut is sufficient. In unique.log we find private singleton cuts by turning off exactly one clause in the full theory. There are 23 and 16 respectively here. The prediction of at least half the original candidates being proved mandatory by this phase fails in the larger case. An early witness routine passed a constant sentinel as a real variable and failed. The corrected version removes it from assumptions.

Both forward and reverse greedy removal based on the remaining request conflicts reached equivalent 27-row candidates. Try removing each nonprivate row from the full set and relax alternative proofs, avoiding previously consumed cut variables and the other incumbent rows. Each successful model yields a fresh disjoint cut. In pack.log this adds four and nine disjoint cuts, proving bounds of 27 and 25. Two larger-case rows did not yield further disjoint cuts. audit659 rechecks each complete model against every optional row and verifies the full conflict by independent unit refutation. The proof needs no optimality of the packing heuristic.

## Upper bounds and completeness

Equality forces one clause per cut and no others. This reduces potentially 2^1125 selections to 1920 for 16→0. Compile one relation covering that entire residual domain. Add a fresh negative selector to each residual clause and a negative request selector to each required caller factor. Project all physical coordinates by resolution, folding equivalent request selectors by OR. Every remaining forbidden edge decomposes into required request groups and a set of option flags. Compare to the full negative request CNF via a common refinement of both caller partitions.

For each expanded full forbidden request edge, at least one mixed forbidden edge with caller part contained in that request must have all its flags active. This condition is necessary by asking for just the named edge. It is sufficient by upward closure of failure. The converse follows by clause inclusion. The larger case takes 163329 resolution pairs and 11341895 forward checks, yielding 683 mixed edges and nine distinct nontrivial flag tests. The exact search over 1920 choices gives 160 optima, with two endpoint choices independently projected. The smaller case takes 15526 pairs, 452 mixed edges and seven tests, leaving 12 of 80 choices.

The second verification eliminates individual options whose strongest possible extension with all other blocks enabled still fails a test. Then for each test it examines only remaining choice dimensions occurring in that test. Just 19 combinations per theory across those tests suffice to certify the complete Cartesian product. The nonconstant menu sizes are 3,2,2 and 2,2,2,2,5,2 respectively. audit.log names all clauses. Exhaustive checks on 3540 small selections agree with the flagged projection. These operation counts concern different phases and exclude derivation of the original caller theory and initial sufficient subsets.

## Reproduction

Run bash "$E/replay.sh" in the pinned Slot with E here. Next allow the grounding rows pinned for repair correctness to vary too, and test whether these optimum counts are conditional on that restriction. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 01eee2174df275a86b80eb972fe71b6859b1db5267f671c109b107d16d0212c5.
