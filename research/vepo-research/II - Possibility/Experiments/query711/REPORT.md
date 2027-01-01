# Exact pricing and tie selection on a real 63-quadrillion-effect family

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. Packing710 1ba333a1ffa2b5d79b15a3491b733d9b09a752d842fa691473f1b5db5d200370 double.log defines the adversarial input. On 16→0 at real occurrence byte lengths, exactly 14 distinct efficient changes remain out of 63331869759897600 potentially efficient effects. There are two answers at each price in main.log. The least-byte price is (41,12113,55), the least physical fee is 53, and the least path count is 40. Under unit occurrence fees and no prepaid paths there are 105553116266496 tied visible repairs at (40,54,54) and 26388279066624 more at (41,56,53).

## Query proof

Price the weighted diagram of symbol707. Compute the file identities reachable under each node. Memoize by node plus intersecting already charged files. On high branches charge only previously unpaid files and add the positive occurrence price. On either branch add its Hamming offset. All remaining costs are additive for each such state, so suffix domination implies full domination. Equal prices aggregate by summing counts. Rank and inverse partition each exact price by branch and residual price. As Sol stressed, unique traces and jointly attainable Hamming matter. Every trace in the reduced family is a distinct effect at its true minimum physical fee. Recover a pair by fixing the final observations to old XOR effect and solving the remaining minimum mismatch. Recheck actual byte and path bills even under an alternate unit preference. This synthesizes [decision networks](https://arxiv.org/abs/1802.08637) and [enumerative coding](https://ieeexplore.ieee.org/abstract/document/1054929) for projected endpoints with repeated paths.

The main archive used 102 solver states and 27900 diagram operations. Byte pricing visited 775 states, 2201 extensions and 10245 Pareto slots, unit pricing 775,1339,1471. The original paired numeric optimizer also computed the two unit prices and summed 131941395333120 plan traces, using just 126 solver states and 248 Pareto slots. Trace counts alone lack a general distinct-effect guarantee. The symbolic method has extra setup. Its advantage here is projected identity and repricing. All 14 real-byte identities matched directly. Greedy710 also matched, with six real-byte winners. Tests included both endpoints and middle ranks of large ties, 48 historical comparisons, a repeated-path example and 1836 exhaustive tiny discount queries, 460 infeasible. No mixed execution. Replay bash "$E/replay.sh" with E here. Next integrate, recover and audit an actual high-rank repair from immutable source.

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

Evidence 9400ab1bf856a91e095ee43fdb45df59edac52a625d2d11a4275fa1dbba83890.
