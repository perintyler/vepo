# A discrete improvement beyond weighted support

Private bb959f2628803b4ea3576d14e16ea6e559599aa4ac9513f6b3da28fc5e85dbd4. split774 18d0d09457d441d4dbbf04aacd68e28ddff6f60a1717c82db00898c1151bb874. Bash "$E/replay.sh", direct runs preserved. Same source pair, double mode 426, bill cap 65,536. Follow front773's [biobjective](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) joins with separate final slopes per branch and the better feasible incumbent from split774. Forbid a sign by adding H₀+1 to its nonnegative disagreement. Use partial disagreement ≤ H₀ and allow an empty answer if all continuations lose. This is exact for improving or tying the incumbent even when it comes from the opposite branch, as Sol observed. Tiny tests use a common cutoff across both signs at each layer with a representative. 400 grids and 848 classes processed, comparing qualifying classes to brute force.

On the change-400 branch the answer is **65,533 bytes, 90 paths, 434.069391411 mean disagreement, two ties** for disagreement then bytes. 4,055 active states including root, 4,534 candidate products and 4,474 frontier records, width eight. Exact rank and physical optimum verified independently for the selected output. This improves the previously supported 65,528-byte witness by replacing changed occurrence 1709 (94 bytes) with 831 (99 bytes). The solution lies above the supporting line between bills 65,528 and 66,910, hence cannot minimize any positive weighted sum of the two objectives even restricted to this side. It is a real discrete example of the limitation of scalarization.

Without change 400 we hit the 250,000 cumulative point guard again at width 157. The two supported endpoints here exchange changes 1459 and 1464 costing 31 and 7,143 labelled bytes in crates/vepo-project/src/live/queue.rs. No global optimality conclusion. Next split on 1464, reuse the original population throughout, and ask whether either remaining side can beat or tie the now exact incumbent.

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

Evidence 0a5ff6132338517a1d8a7f43bac3e55c7e41710608a3ff4cbe15f9a77a396f57.
