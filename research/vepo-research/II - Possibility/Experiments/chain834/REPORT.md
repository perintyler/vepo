# Merge exposed price chains and recover hidden degrees exactly

Private 7995315fa87895c6330ba10a5b1da86baf68340c749b245254c89bcf1ccb9c2f. defect833 2c2de932ca492c17d6e038a2da4c6c05dfbef40d72d1ba124e115c309efa4ef6. Direct serial runs, bash "$E/replay.sh" from Slot. Extends [near-convex min-plus](https://arxiv.org/abs/2305.01593) comparisons to sparse support and exact visible counts with a different work parameter.

At each product take both child lower chains, retaining all collinear points. Start at their left ends. Advance the smaller slope run or the Cartesian product of both equal-slope runs, omitting the one shared start pair. Compare slopes by cross multiplication. This enumerates every pair of child minimizers sharing a supporting price once. Adjacent exposed faces intersect only at their common vertex pair. For any emitted sum degree, another minimizing pair has identical reduced cost at the supporting slope. Both children must individually minimize it, as Sol confirmed. Thus all ties at this degree are covered. Add products of visible multiplicities over distinct minimizing splits. Never interpolate through skipped integer degrees. Form supported sum degrees by bitset shifts, remove the emitted degrees and intersect shifted child support masks per residual degree to evaluate every remaining split.

A sparse adversary has left support 0..n−1 and right support multiples of n with both prices strictly high between endpoints. Nearly all n² unique sums require fallback. Entirely collinear chains sharing a slope can also require n² pairs. With chain order given, besides support operations, work scales as chain lengths plus tied Cartesian products plus residual splits. No universal subquadratic result. 800 sparse tests, long ties, off-chain and physical exhaustive controls pass.

All 24489 layer price and count pairs agree. Baseline 12300717 pair slots per price, savings on each of 26 cases for all three prices.

|price|exposed local degrees|residual degrees|tie slots|fallback slots|total pair slots|
|---|---:|---:|---:|---:|---:|
|bytes|599415|80235|120039|1631778|2280931|
|unit|635036|44614|9822635|279118|10176086|
|signed|634183|45467|1096326|894993|2210379|

The byte pass reduces candidate pairs by 5.39×. Add 4383879 ordering charge units, 587502 slope steps and 1191385 mask input terms, plus unchanged compilation and nonproduct work. No runtime conclusion. The unit case concentrates 9655025 slots in tied blocks of at least 128 slots. Next multiply the count polynomials there directly and account for packing overhead.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence b30425279d6c4e1fd9c551db8ffe0d6b374a8508e2e6fa2a8cf3d7ae2db51819.
