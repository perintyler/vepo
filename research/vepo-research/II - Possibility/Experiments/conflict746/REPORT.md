# Independent Boolean projection verifies the 251-digit count

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb. peel745 40fa779509a7ab90232f95d13a0865c1836d289da9186eba3b430c9bbaf1baeb. Both Boolean policies match the full integer for greedy at Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. This check uses the final-only formulation from integer735 and a distinct integer-GCD diagram implementation. It shares parsing, source inputs, probing and planning ideas. It checks the total count only. No conclusion about the fee sum from this method.

For hidden pivot x let incident constraints have low and high cofactors L_i and H_i. Eliminate via (AND L) OR (AND H). Common factors shared by the two lists may be extracted first. Policy True also moves each L_i OR H_i outside before taking the products, replacing L_i by L_i OR NOT H_i and symmetrically for H_i. Their original values are unchanged wherever the extracted condition holds. Policy False uses all ordered cross factors L_i OR H_j when the pair count is at most the sum of list lengths plus three, else the direct products. This [resolution](https://arxiv.org/abs/1502.02799) on arbitrary Boolean cofactors follows by distributivity. As Sol stressed, keep diagonals. For x AND a as a single factor, deleting the diagonal admits a false. Each disjoint pair L_i=a_i, H_i=b_i gives width two in the resulting factors versus 2n variables of joint support, but can have quadratic output size. Neither policy applies after the hidden phase, when visible summation must preserve multiplicities.

Original projected total solver on greedy failed at 160000 cumulative nodes. True uses 85084 and False 67782 including 1168 pair operations. Double drops from 133753 to 62182 and 50894 respectively. (16,0) 7 agrees on both policies. (8,0) 0 and (16,0) 5 both remain unresolved. Both policies also match exhaustive pairs on 400 grids, 1196 distinct projected effects. Replay bash "$E/replay.sh". Next generalize guarded pair operations to weighted minima by exact cancellation.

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

Evidence 7a3cdeb91460391aa8ade4338c8bbc67dacb94602bf08cd69ce49461e8e37395.
