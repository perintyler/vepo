# Exact inverse of the six-mask priced Pareto query

Private 24b645cc09ab32cc1db2d7f92ea12f43fc9dd22593a7d0b1436d121ced44f8dc. Across all physical inputs satisfying the lexical and seam base B in 16→0, the unite677 guard characterizes **exactly** the inputs returning the same six masks and prices as query 5, including every tie and excluding every extra mask. The direction of any changed occurrence need no longer be prescribed. At least 2^515 distinct attached input maps occur even after intersecting with A. This is one inverse query on the static model.

## Local necessity

For each desired efficient mask m and bit i in it, consider undoing just i. If a final hard clause fails, i supports its only satisfied literal at the desired output after deduplication. Otherwise the smaller mask must change caller equality or increase a nonflip objective. Undoing a flip cannot increase prices without introducing some newly changed charged occurrence. A caller equality failure similarly requires a newly differing caller. A touched conjunction cannot be true both before and after m. Hence any newly differing occurrence or caller must be initially false, still false after m and true after undoing i. It touches i and at least one other flip of m. Consequently each deletion requires a disjunction over incident critical clauses and potential activations. No assumption about disjoint interactions is needed. In the simple one-touch case Sol's counterexample shows local necessity is insufficient. For x∨y from 00 with one path and charges x=2,y=1, the x flip is critical but dominated.

Add all six final requirements and caller equalities, with these local conditions. For each disjunction of signed terms discard contradicted terms and force the intersection of surviving literals. Treat an empty disjunction as a contradiction. Test unresolved clauses of P from maximal678 by assuming their negation and propagating. Verified implications can be used in the next round. This is a specialization of [Pareto optimization](https://arxiv.org/abs/1802.08637) to recognition by cheap necessary witnesses, paired with the lower-bound scope proofs of minimum676.

## One byte bound finishes the proof

Direct679 obtains 28 further clauses in one round and one in the next. Eight unit signs remain unresolved. For the reference (11,1960,17), occurrences already forced active on at least one side of a touched conjunction total 1960. In order 1029,1030,1031,1032,1033,1034,1036,1049, violating the respective required signs adds at least 235,27,53,55,132,114,90,260 bytes. Thus P is necessary. The seven competing-mask certificates in maximal678 imply the rest of the guard. Conversely unite677 and the induced relaxations guarantee precisely the required answer. In fact among inputs returning those six masks as the entire efficient set, the single byte bound ≤1960 for that mask suffices to recover all prices.

Direct679 uses 3309858 unit literal scans and 48624 candidate term visits. Separate Tseitin encoding with subset-sum propagation also verifies P. Its simple unit pass alone initially leaves 48 residual checks with criticality, 140 without. Using only paths in place of bytes leaves eight unproved signs after failed-clause propagation. Tiny679 checked the necessity and forced byte calculation on 146 exhaustive nonzero efficient masks. The proof gives no general guarantee that single deletions plus one price threshold suffice elsewhere.

Replay bash "$E/replay.sh" in the pinned Slot with E here. Prior maximal678 2adc20fe1f9dcc7511f3ff82220168b4cc8e031308a0c1cb646be02bd174f445, unite677 e94cae4f9df25ce14e888656a58737b016de7063275cfac0b87ea6d455084c86. Next integrate a checkable certificate from the original source inputs and audit a selected non-anchor output.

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

Evidence 6657b3ace0ade4ef3ffca88bf475fb07e2b75e1418c76ec7df266d986f97d1f0.
