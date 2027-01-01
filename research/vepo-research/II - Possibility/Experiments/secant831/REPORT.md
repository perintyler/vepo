# Integer cutting planes for the physical distance price

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. probe830 c403e62eb78429c3ac46e465d05bb7ec7fb580463159384d90bf31a38f3a831f. Direct runs. Replay bash "$E/replay.sh" from Slot. A one-dimensional specialization of [Kelley cutting planes](https://epubs.siam.org/doi/10.1137/0108053).

Every scalar query yields an active line c+λ(d−t), a global upper bound on the pointwise minimum. Keep an increasing line active at a left probe and decreasing one at a right probe. The sign of any active line justifies dropping the far side of the probe, since that line strictly worsens there. Zero slope certifies the maximum. The minimum of the two lines peaks on integers at floor or ceiling of the intersection. Stop if its larger such value cannot improve the incumbent. Otherwise probe the nearest interior integer and update the appropriate line. Initialize at zero and a signed bound larger than the charge range. After 16 probes use bisection so even a poor interpolation sequence has logarithmically bounded remaining work.

Sol's example with g=N−x and lines g+3^(N−i)(x−i−1) for i from zero through N−1 forces unit steps from zero if g wins the tie at N. Each line i is minimal at i and intersects g at i+1. With N=80 bisection caps the observed count at 23 probes versus two with opposite tie resolution. 3600 random and eight adversarial comparisons pass against 957598 line-grid terms. All exhaustive signed and byte controls, sharp and constant examples pass.

All 26 workloads retain all 233 objective and visible count pairs. 2488 scalar traversals fall to 1032 and 4878027 node visits to 2098174. No panel bisection, maximum 14 probes. Pair charges vary with equal bound certificates, 721834 to 721493 overall. The same partial sum as probe830 improves in 26 of 26 from 6611432 to 3512711, excluding 2670821 sort units, 722048 alternative extensions and compiler. No timing claims. Next integrate the cold query and physical audit on the guarded private Delta.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence c1b08e354e7a7643559e360dccda14e043f7b734c6c21106943726e417b3d2e8.
