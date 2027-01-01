# Narrow runs of large degree defects

Private 7995315fa87895c6330ba10a5b1da86baf68340c749b245254c89bcf1ccb9c2f. native832 91b72985273bb37b1b9008dc38b5f49556dd673c62d728ce516037b87348fd99. Direct runs, bash "$E/replay.sh" from Slot. All occupied degrees of the same 26 cases. Full all-layer min and visible-count DP over labelled factored proofs. 12300717 product slots per objective. Unit tables checked throughout against face815, byte minima, multiplicities and integer dual gaps at the modes against width825 and spread828. Tiny physical exhaustive, 400 random sparse dual tests and strict vertex family pass.

Compute the lower convex chain of (minimum distance, optimum bill). At any degree d the chain gives the best rational relaxation min_j f(j)+λ(d−j) maximized over λ. A containing segment's slope attains it. Concavity gives the best integer relaxation by checking floor and ceiling of this slope. For either candidate, find the first chain edge slope at least that price and evaluate at its starting vertex, using the final vertex if none. As Sol points out, (0,1),(2m,m),(4m,2m+1) has rational value m at 2m and integer optimum 1 despite a strict vertex. Charge integrality cannot justify rounding the relaxed value.

|charge|strict vertices|on chain|integer tight|largest rational gap|longest run above chain|
|---|---:|---:|---:|---:|---:|
|labelled bytes|4674|7286|7274|8257|12|
|unit|149|7871|7831|120/17|16|
|index mod 13 minus 6|699|7679|7467|3|6|

8163 occupied layers per objective, zero root holes. Byte supports comprise 89.3%. Only 17 gaps exceed 1000 bytes. Double has 668 of 732 on chain and greedy 643 of 702. These are root measurements. Replicated workloads preclude independence claims. In [near-convex min-plus convolution](https://arxiv.org/abs/2305.01593) the maximum vertical error is an important parameter. The byte result suggests testing an alternative parameter, the number of unsupported degrees in each intermediate product. Root support need not persist at intermediate nodes. Next merge lower chains preserving every exposed tie and solve only residual degrees by exact fallback.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 3366b1fd183569855ddfa089123c6959f87a9e7f29d6cfbc1840e1fd7b37d04e.
