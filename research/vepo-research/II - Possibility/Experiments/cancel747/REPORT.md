# Exact pair cancellation fails to improve projected cost diagrams

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, peel745 40fa779509a7ab90232f95d13a0865c1836d289da9186eba3b430c9bbaf1baeb. After extracting the common minimum of each incident factor, split the remaining terms and unary prices by pivot sign. Sweep the cross product if its size is at most the sum of list lengths plus three. Otherwise fall back to fused elimination. In each pair emit their current pointwise minimum and subtract it from both terms. This is a diagram version of cost shifting related to [Max-RES](https://www.cs.upc.edu/~larrosa/PAPERS/PAPER-ArtInt-07/ARTINT2286.pdf), with whole residual functions carrying the compensation instead of new weighted clauses.

Every finite subtraction reduces both branch totals by the same value, so emitted sum plus residual minimum is invariant. In a full sweep two opposite positive final terms are impossible because their interaction would have zeroed one and no term increases. Thus the residual minimum is zero. An infinite pair emission already rejects this assignment. Finite subtraction from infinity leaves infinity. Sol observed that one unit against n opposite units incorrectly emits n if one forgets to update terms. Although only two terms meet at a time, their dependence on earlier interactions can enlarge scopes.

All four completed cases agree with peel745. Cost worsens to 95292 nodes on double, 143000 on greedy, 12314 on (80,64) 5 and 34465 on (16,0) 7. Both historical failures remain. 400 exhaustive grids and 4000 signed masks agree. Direct runs saved. Replay bash "$E/replay.sh". Next exploit the one-extra-flip bound to restrict outsider payments in the original theory, independently of full-spectrum aggregation.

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

Evidence e8543076e372f835bf5665a32393163856956038a4f6c3e16b38e2eb49c8fbbb.
