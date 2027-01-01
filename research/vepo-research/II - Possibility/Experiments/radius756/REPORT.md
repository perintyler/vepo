# The radius of effective cost inference

Revision c634b32fd499103a695fd3b978c57270a8ab356250b2ed8beff3fb3a635cae97, native755 32a0c2feaa25bbee1cc39efb8817a297a60e79d82e96f563e23b2e5347189774. For general slack k infer a unit only when disjoint forced payment excess exceeds k or propagation contradicts the assumption. Use actual prices and extract the first k+1 coefficients after hidden projection as in slack739. Every pair within budget remains. Beyond-budget completions cannot affect the reported prefix. Unlike the integrated two-grade index, these larger-radius calculations support aggregate counts only.

**25 of 26 at k=2**, up from 19 in slack739. Every available prefix matches. (8,0) 0 through 3 have 663204676 additional results at cost four. Mask 8 has 1271402945. Four of six stress cases complete at k=4, including both constructions and (8,0) 8. (8,0) 0 at k=4 and (16,0) 5 at k=2 and k=4 hit 160000 nodes, after hidden elimination completed in 15731, 25532 and 24708 nodes respectively. New failures occur in visible summation. Multiple method changes versus slack739. No time savings inferred. Initial test driver shadowed the radius with a work key and failed. Preserved both versions. Corrected driver passes 400 exhaustive grids at both radii. Headroom recovered before full serial check. Replay bash "$E/replay.sh", direct runs saved.

## Why one step can change the ordered width exponentially

Adapt Sol's complementary-bit example to the actual paired abstraction. A gate g and two n-bit arrays are physical. Visible labels are g then all g AND x_i then all g AND y_i. Start visibly all off, so any x,y can be hidden initially. Require x_i OR y_i when g is on. The only nearest output at distance zero is all off. At distance one turn on g alone to reveal any of 3^n possible vectors. Every x-prefix leaves a different requirement on the y suffix. Thus the specified blocked order has 2^n distinguishable nonempty residual functions across its cut. Some skip the next variable, so this is a frontier argument. Under interleaving a constant number of states suffices. For even n matching adjacent bits within each array instead gives the same count and a single nonempty residual at the cut in the original order. No nontrivial aliasing is required. This is an [ordered representation](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) boundary. Explicit checks through n=8. The factored solver at n=32 created 876 nodes in either case and counted 1853020188851841 additional outputs. Its unrestricted choice of plan and separated factors avoids the specified monolithic frontier.

Next measure the graph of the actual projected factors and replan the visible phase separately.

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

Evidence 0d0c50bea20d75fc86b67b028ec6789c1cb8693393ac92716277642056b091f3.
