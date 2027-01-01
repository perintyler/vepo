# Move the common products before doing degree arithmetic

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. factor793 12405f554111b032f0e7c70656b01d4e7e4157dc84c310c07921358f1818a71b. Direct runs, bash "$E/replay.sh".

Maintain each proof as a positive mask, a degree offset and a multiset of interned alternative factors. Products concatenate factor lists. At an alternative extract the common mask and the multiset intersection, then intern the remaining sum with both relative shifts. Rebuild residual products by joining the smallest spans first and reusing commutative gates. Apply [factorized provenance](https://www.cs.ox.ac.uk/dan.olteanu/papers/oz-icdt12.pdf) and [reverse derivatives](https://arxiv.org/abs/1301.3847) at exact minimum distance. Distributivity preserves the complete polynomial including coefficients. An extracted factor was disjoint from both residuals in its original products, hence remains decomposable. Sol emphasized equal normalization and accounting for expansion. No guarantee of minimum size. Different product groupings can break sharing with a third expression.

All 852 small degree classes passed, plus a planted repeated factor with spectrum 1,2,1. Both original source spectra matched at every degree. At the modes all votes and the scalar tie-broken upper endpoint of rounded785 matched. No rank order claim.

| fixture | original vote splits | mask-only factor793 | shared products | new degree states | original → rebuilt arithmetic pairs |
|---|---:|---:|---:|---:|---:|
| double | 1900932 | 1192353 | 786254 | 124441 | 1329578 → 910575 |
| greedy | 8822573 | 5270390 | 2605668 | 364658 | 5392855 → 2721257 |

The same split counts apply to one exhaustive additive query. On greedy the reverse updates fell from 19267256 to 5636703, with 215926 extra mask contributions. Distributivity processed 176574 factor list entries and pulled out 28066 shared factors across alternatives, counting repetitions. Upstream diagram construction is unchanged. This experiment incurred the original arithmetic too for verification, so these are separable pass counts. Next bypass original arithmetic altogether and compare on the complete history panel including low-benefit controls and memory limits.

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

Evidence 155d5c78bc4f5acbe68e78c12ebc5ae12496e5db099ec89ba99a0140423e42e5.
