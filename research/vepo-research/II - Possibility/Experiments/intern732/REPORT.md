# Compressing residual keys shifts failures to total scanning

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, cut731 f51d2d77d116be0f71cb56ce6849637378a950d3b7a2a46c01d8ef3a30747388. Cache an exact clause set within one fixed namespace. Each immutable signed clause gets a permanent integer ID. Use either a tagged bit vector or a tagged array of sorted IDs. Stable IDs and deterministic selection of encoding make equality equivalent to set equality. As Sol noted, handle free visible variables outside the cache. This changes storage in [component caching](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf) without changing the pure search tree.

In double at the 2M naïve cell prefix, 3629 interned clauses and packed keys take 147298 charged words, around 13.6 times smaller by that measure. The metric charges one word per interned literal and clause header plus key payload rounded to words. It excludes Python object overhead, dictionary and count storage. The run continued to 15536 states, 12831614 naïve versus 873705 packed charges and then 40M scans. This is a reduction in accounted representations with more work attempted. No evidence of a time speedup.

Also try both-polarity probing without alias contraction and sequential clause [vivification](https://arxiv.org/abs/1807.11061) on the absolute final-only formula. Double at the same naïve threshold now needs 219525 words and still fails by scans. The search tree changes here. Failed cases retained.

**18/24 historical totals independently confirmed on the final-only model.** Newly verified (16,0) 7 is the 228-digit case from residency725. 4637 counting states, 5257701 scans and 140501 key words, versus 1468371 naïve cells after preprocessing. The savings in matching this total are enabled by preprocessing since the new raw cache charge also fits. Same unit simplifier and probing components as before, no paired theory or weighted elimination. The remaining six and two constructed examples hit the scan limit. The 400 exhaustive cases include 1196 outputs. Scripts ran directly once. Replay bash "$E/replay.sh" with E here.

Next use the weighted method as a bidirectional code for selecting real visible outputs. A second count on double remains open.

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

Evidence 7ed953f352600cc69833f725c07084654d459252dae48851efa6fc6d509193db.
