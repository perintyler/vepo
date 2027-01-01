# Many different degree tables have literally the same shape

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. monge791 2774c45cac28469c314f5bfebd1ec3357d03cb468f35739171c5bd946e402b93. Direct runs, bash "$E/replay.sh" from Slot.

At a requested min-plus convolution, subtract the first finite degree and both of its costs from each input. Retain each finite relative triple (position and lex cost). Sort the two operand sequences as an unordered pair, include the exact list of requested degrees shifted by the sum of degree offsets, and cache the normalized answers. Every candidate's degree and cost translate by the same pair of offsets, so restore by addition. Sol notes supports {0,1} and {0,2} of equal zero entries give different answers even against a singleton. This adapts [edge normalization](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) to sparse convolutions with explicit demand. Cache only products of at least 32 potential combinations. LRU capacity counts 90000 positions including keys and answers. Use [Monge](https://drops.dagstuhl.de/storage/00lipics/lipics-vol283-isaac2023/LIPIcs.ISAAC.2023.16/LIPIcs.ISAAC.2023.16.pdf) acceleration on eligible misses.

Every hit and every accelerated miss checked against exhaustive, including 1000 synthetic sequence pairs, swapped translations and changed output masks. Same unpruned scalar query and results.

| fixture | full split slots | Monge alone entries incl fallback | with reuse | normalized entry charge | hits | nonconvex entries on misses |
|---|---:|---:|---:|---:|---:|---:|
| double | 1900932 | 1254368 | 534354 | 778547 | 943 | 284430 |
| greedy | 8822573 | 8000023 | 2121065 | 2190174 | 3246 | 1812124 |

Greedy nonconvex fallback falls from 7260190 by about 75 percent. Actual feasible entries, excluding hole tests. This is no timing claim. Computing and hashing normalized sequences, comparing keys, sorting, checking convexity and computing votes remain. Full scans to verify results were additional. Cache reuse in this experiment depends on exact input costs at one price. Next remove that dependence by extracting common literal offsets from the labelled proof before applying any scalar weights, and test whether the quotient also accelerates all occurrence votes.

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

Evidence 09e410f276201790a03521dc79d784136804e28eefc70f322cd141adb1279b30.
