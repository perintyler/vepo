# Certifying a sparse repair program against a different target

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Given the saved Frontier algorithm's tables for one model, verify their ability to retrieve all nondominated edits with prices on a second model. Relabel by signed occurrence path, position and length and then prove the program on the target constraints. A descriptor match alone supplies no semantic guarantee. No target frontier compilation in verify655. The two intervals share a starting revision. Related [Hamming search](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/DantsinEtal02TCS.pdf) and [multiobjective networks](https://arxiv.org/abs/1802.08637). The transfer argument combines local lifting with a certificate covering any rival via unavoidable costs.

## Proof

Use signed Boolean variables with TRUE reserved. The local plans come from the compiler, with an empty identity response on the passing pattern and unique masks. Verify each represented guard exists in G and each omitted guard is already entailed by F. Group by the mapped tables, charging disjoint variable sets including all their guard and candidate edit variables, and disjoint incident chunk paths. No hard row, caller or occurrence can touch two such sets. A missing pattern requires a refutation of its old domain.

For each local entry prove that on the old guard pattern when its rejection tests are absent, it hits every failed guard, violates no touched hard row, preserves all touched caller conjunctions and charges exactly its changed occurrences. Use unit contradictions for all threats and multiset equality of residual endpoint terms after known facts for prices. Untouched constraints and the other components' obligations then permit simultaneous edits.

Fix any target repair T and one minimal hit of each failed pattern inside it. Infer mandatory flips from old forced signs and opposite final signs given those hits. For every hit case require a table choice whose rejection tests are impossible for any such pair, via a preserved caller contradicting rejection or unit refutation on two copies. Charge the choice in either of two ways.

* A strict local improvement has upper cost weakly below mandatory switch, path and byte lower bounds, with a strict coordinate. The latter count only unconditional occurrences of mandatory switches for the physical objectives.
* A subset choice uses only mandatory flips. Every deactivated chunk stays off, and every possible new activation must persist by final implication on its other factors.

Thus a simultaneous choice weakly dominates T by summing disjoint charges. If no strict improvement holds, the union is a subset of T, hence equality in toggle count forces identity. This last step is essential to retain all ties, as Sol showed. Query composition still filters dominated alternatives. The argument proves sufficiency only. An incomplete proof declines.

## Findings

Of eight directed transfers between 16→8 and 16→0 with layer choices, five certified. Each success used five subset and three strict local comparisons. Both grounded directions work. Both original-to-grounded transfers work. Original to original works only in the forward direction. Every decline has a concrete mismatch. Reverse original transfer falsely offers 1419 on an old model, as does reverse grounded-to-original. Forward grounded-to-original can report (1,1,1055) when the real frontier has (1,2,1309) and (2,1,1081). comparison.log records full counterexamples. Independent target compilation plus exact projection onto the union of relevant local bits found no mismatch on successful pairs.

Grounded forward fresh compilation charges 902714 scans and 184093 packed unit lanes. Initial verification used 193307 scans and 220401 lanes. Batching and direct recognition of caller contradictions reduce lanes to 54876 at unchanged scans, with 16259 incidence charges. These are selected operations. Input extraction, source program acquisition, mapping and checking overhead remain. No timing claims. Initial version assumed mask hits from trusted construction, now explicitly checked. An intermediate pooling implementation failed due to variable shadowing, preserved in packed.err. Tiny tests cover ties, law changes, caller gains and price shifts. 115 of 1200 theories had no source program, 250 transfers certified with all 3350 queries matching, 294 declined with mismatches and 541 declined without mismatches. The verifier is deliberately incomplete.

## Reproduction

Run bash "$E/replay.sh" in the pinned Slot with E here. Next seek a sparse set of clauses sufficient to carry the same proof through whole families of target theories. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence b9fb42ef04126b3cc091209d9fc9fad33732defafdb301b3d7f185eda5ce90dc.
