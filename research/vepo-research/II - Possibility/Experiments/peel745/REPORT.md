# Pulling common costs out of hidden decisions reaches the second construction

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, moments729 d55876af5d352ae7faed0c28989ff4270059fcd70fc8aa27407266806ce84b91. For constructed greedy on 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf, **2.2362436537077287 × 10^250** distinct visible outputs rounded (251 digits exact in scope.log). Uniform mean minimum physical distance 409.4788583. Minimum 50 with 121734491453521920 distinct outputs, independently matching native738. Two separate partitions, changing label 0 or label 997, reconstruct all four statistics exactly. The first has branch minima 51 and 50. Both branches of the second have minimum 50 and half the ties. These checks share aggregation logic. An independent total remains desirable. No frequency inference or execution claim.

## Transformation

For hidden pivot x and each incident factor f(x,Y), emit m(Y)=min_x f(x,Y) as a separate factor. Replace f by f−m wherever m is finite, retaining infinite alternatives. Where m is infinite either branch loses under m, so arbitrary nonnegative residuals there are harmless. The sum of the extracted minima and the minimum over a **common** x of the remaining sum is the original minimum pointwise. A conjunction can still make the independent minima jointly unattainable. Implement the transformation by a synchronized recursion over the two cofactors. Subtract a shared finite shift before lookup and reapply to m only. Place each extracted factor in its own next bucket. This synthesizes [cost function network projections](https://miat.inrae.fr/degivry/Cooper10a.pdf) with [edge-valued diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) for projected minimum-fee output statistics.

Sol supplied a separating family f_i(x,a_i,b_i)=[a_i≠b_i]+x. With order x, all a, all b, summing first or emitting one projected function requires 2^n distinct normalized residuals at the a cut because each has a different unique minimizer. Pulling the distance terms out separately leaves nx with minimum zero. Keep the pair factors separate and the subsequent disjoint sums stay local. This lower bound applies to materializing a specific ordered function.

Greedy hidden node creations 80246 to 21686, 116226 total within 160000 where the previous full moment run failed. Double hidden 53135 to 19284, overall 109611 to 70585. On (16,0) 7 overall 32371 to 23497. Also matched (80,64) 5. Failed to recover (8,0) 0 and (16,0) 5. Dense and exhaustive small checks on 400 grids, 1173 effects and 4000 signed queries. Direct runs archived. Replay bash "$E/replay.sh". Next independently count greedy with Boolean conflict factors and investigate further splitting the residual minimum.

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

Evidence d265d81ca9c7baae7cc801b111e6b4a7f020c84ed7becbe2c1e593367f758db0.
