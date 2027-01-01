# A price-independent quotient for both reverse voting and optimization

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. reuse792 720a5596d00f92fb3a041281c8dc1f0162f4faa446d52de0a8bd1cad66a8f905. Direct runs, bash "$E/replay.sh". Preserved an absent-degree branch failure before applying the envelope783 fix to both lookup and release.

Regard a labelled proof as a polynomial of t for degree and one variable per positive visible representative. Negative literals contribute 1. Sums are disjoint, products have disjoint variable sets. Move pure literals to edges. Products unite their two extracted positive masks, and sums pull out the intersection. Normalize costs by moving common degree shifts to the parent as before. Intern identical residual nodes and commute products and additions, retaining both operands even if equal. This is a syntactic sufficient test for sharing, related to [factorized provenance](https://arxiv.org/abs/1104.0867). It requires no observed prices.

By induction each root monomial keeps its degree and positive assignment. Apply [reverse differentiation](https://arxiv.org/abs/1301.3847) at ones to the requested coefficient. A marked edge's vote contribution is outside multiplicity times inside coefficient at the matching degree. Accumulate across uses before scattering to mask bits. Sol notes overlapping products would count exponents. Negative frequencies are complements. For arbitrary signed linear costs, complement aliases contribute a constant and a negated coefficient, and positive masks contribute their sum. Addition minimizes and product convolves. No rank order or witness recovery claimed for this reordering.

852 tiny classes across 402 grids agreed on all votes and three cost vectors. On both unpruned modes at delay eight all original occurrence counts matched and scalar 0.0003 endpoint plus tie break agreed. Results for reverse pass, same split counts for per-price exhaustive value optimization on the new graph.

|fixture|live proofs → new nodes|degree states|degree splits|updates|
|---|---:|---:|---:|---:|
|double|12483 → 4081|565014 → 273528|1900932 → 1192353|4251854 → 2645509|
|greedy|19573 → 6777|1793404 → 751522|8822573 → 5270390|19267256 → 11430938|

The expected twofold split reduction failed. Extra mask edges charged 125819 and 420631 contributions, scatter lengths 1501 and 1503. New proof construction and prior compilation still count. Next use distributivity to pull out whole shared subproducts, and rebuild arithmetic to test how much remains of the original degree convolution.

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

Evidence 19ef43347550ddd361a5909a68ec226d9d641174fde647f5eb081696979515b9.
