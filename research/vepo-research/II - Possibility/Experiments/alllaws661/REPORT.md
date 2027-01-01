# The complete family of positive caller preserving theories

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Keep lexical rules and syntax guards. Choose any subset of the extra grounding clauses. Sufficient means exactly the same feasible requests for simultaneous presence of caller labels as under all clauses. Downward closure forgets absent labels, exact images and multiplicity.

| Interval | Options | Essential | Minimal cuts | Sufficient sets | Inclusion minimal | Contain some minimum, among sufficient |
|---|---:|---:|---:|---:|---:|---:|
| 16→8 | 714 | 41 | 33 | 8505 × 2^673 | 192 | 4/5 |
| 16→0 | 1137 | 49 | 34 | 152543250 × 2^1088 | 12800 | 512/1125 |

This is a synthesis of [equivalent subsets](https://arxiv.org/abs/cs/0211031), [minimal hitting sets](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf) and [component factoring](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf). The method filters caller selectors by projected differences before compiling the joint relation of caller and grounding selectors. Sol's example with request x and optional clauses ¬x, ¬x∨y, ¬x∨¬y gives both a unique minimum and a larger irreducible alternative. This happens in both intervals. Minima have 32 and 28 rows with 96 and 640 ties. Larger irreducible selections reach 33 and 32.

## Exactness

By monotonicity, dropping clauses only gains requests. Any gain contains a full forbidden edge, choosing one caller per OR group in that edge. Start with the individually required rows A from minimum659 and unpinned660, 25 and 16. Project A and full onto positive requests. Refine their two caller partitions jointly and discard all full forbidden edges already forbidden under A. Only 68 and 96 refined edges survive, representing 1602 and 4992 concrete choices. All other requests are irrelevant to containment, including any supersets whose proper subset already witnesses failure. Keep all 62 and 102 individual caller IDs occurring in those choices.

For proposed flags U resolve switches existentially with conditional clauses and just these callers. Refining the remaining edges again by the joint aliases makes every choice within one refined group interchangeable for this test. For each edge request, collect all projected forbidding terms with caller part contained in that request. At least one term's law flags must all be enabled. Dualizing each disjunction gives necessary hits in U, dropping supersets across requests. Hitting every cut with A fixed suffices even if arbitrary other laws are added. To prove necessity in the unrestricted problem give each cut C a model of all laws except C enabling a request forbidden under full. When the request instead has a unit refutation with C disabled, bring in flags from the refutation and retry. No completeness guarantee for this heuristic. Here every final cut including each singleton in A has a checked witness and full refutation. The all-remaining-flags control independently matches the restricted cut family using the same projection kernel.

Each bit in a minimal cut matters. Disabling precisely its cut fails and restoring any one member hits every cut by the antichain property. The remaining options are free. Within independent cut components enumerate just local hits, multiply cardinality polynomials and include a binomial for free bits. A mixed radix code with unrestricted bits as final quotient ranks and retrieves without traversing prior solutions. Local minimality composes, and containing a minimum factors by whether each local choice contains a local optimum. nav.log records exact coefficients on essential bits. Width is instance dependent. A single wide cut defeats this local enumerator despite its simple OR function.

## Work and checks

Direct all-flag resolution left pending switches in the smaller case and hit the 40M forward guard in the larger. Growing the restricted proof with all callers also hit that guard. Removing nonessential flags at each stage can cycle as shrink.log shows. Retaining proposed proofs still hit the cap. Filtering the caller domain needed only one batch. For 16→0 the full and A projections took 99243 and 17670 pairs. Four restricted mixed passes used 8987, 11839, 12529 and 12883 pairs. Projecting every remaining flag after the same filter used 185127 pairs and 14190940 forward charges. For 16→8 the two mixed passes cost 4839 pairs combined versus 4707 on all remaining flags. Discovery of the original seed, source extraction and model checks are extra. In particular the direct filtered baseline avoids repeated model generation. Per-query witness costs appear in part.log. These are logical counts, with no claim of speedup over a timed implementation.

The ranking stage examines 86 and 238 local assignments. All necessity models rechecked, two retrieved theories per interval independently reprojected and 3370 selections in tiny random satisfiable cases compared with direct truth tables, including rank and inverse. Replay bash "$E/replay.sh" from the pinned Slot with E here. Earlier failed attempts hash checked only. Next remove the need for any seed witnesses or prior minimum study.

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

Evidence e474960ef5e27ae7f699c9d2f42c868bf724963f1e15d96b2afa163e6f1ba872.
