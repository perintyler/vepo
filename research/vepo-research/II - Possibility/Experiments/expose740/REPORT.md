# Revealing hidden coordinates explains the billion-output step

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, slack739 4352a5a617dec6d452c3f7334c1cdd2fdaade8f0df443a9d7887dc2fbcc5dec7. At (80,64) mask 5 keep one optimum physical mask {136,137,558,559,585}. Keep every assignment realizing the same visible input before this mask and the unique nearest output after it. Toggle one extra physical switch outside that mask and check final constraints and callers again. Exclude the unchanged output. These results must have minimum distance exactly six. Each has a six-step witness and the only output at five was excluded. This does not say that every distance-six output admits this decomposition.

## Evidence

Top 40 centers by incident occurrence count among 536 candidates cover **2106020029 of 2106020151**, leaving just 122. Center 667 alone exposes 1610612736 outputs across 55 incident labels, 31 unsettled after unit propagation. Centers 80 and 665 add 268435455 and 226492415. No duplicates in these 40. Total 14890 created diagram nodes, 12740 memo entries and 233307 scan units across those projections, plus input and optimum computation, encoding, sorting and overlap tests. Largest incidence 666 is sterile. Same center 667 in mask 7 exposes zero. In (32,24) mask 7 the top 40 give just nine of 19, each nonzero center exposes one. Ten unique histories checked. The high-degree choice is a heuristic and thresholds were prospective. These counts concern static labelled outputs only.

## Why overlaps are small

For each center, compile a [projected count](https://www.cril.univ-artois.fr/~marquis/lagniez-marquis-aaai19.pdf) over incident final flags relative to the common nearest output. Existentially remove all physical switches, then sum visible branches. A nonempty changed set can arise at two centers only if every changed label mentions both. Because each label uses at most two variables there are no triples. For each pair only the four assignments of these variables can affect their joint labels. Test each distinct resulting nonempty set, with all other labels held at their baseline, against both centers' branch products and subtract once if accepted by both. Each accepted set determines its pair by any changed row. Single label x AND y originally false can turn true from either 01 or 10, requiring this correction. Exhaustive grids on 399 inputs with 341 unique cases include 18 duplicate corrections, plus that explicit two-bit check.

Sol's hardness boundary holds even with every physical assignment feasible. For any satisfiable binary CNF, create a label per clause detecting violation and a marker s, all initially zero. The representatives are satisfying assignments with s off. Appending labels s AND x_i adds no distinctions when a non-marker flips. Flipping s now exposes every satisfying assignment instead of one marker outcome. Two exact union counts therefore recover the model count. This challenges any general polynomial bound on each center. Replay bash "$E/replay.sh". Next produce a direct structural certificate for the largest gate and account for the remaining 122.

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

Evidence 82dda495d1f3902b9ad3fcf6e78284e6d988fc818728ccf26c5a9632c6467d19.
