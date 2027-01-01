# Changing diagram order without changing the elimination plan

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, overlap723 b1e9bc24968cb839a932125b10d443ca6230760f9eb569e4ea2717133dd564db. Same probe722 preprocessing and buckets. Test four [edge-valued diagram](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) decision orders on all 26 examples. Graded minimum degree and unrestricted minimum degree each solve 17 historical samples. Reverse unrestricted order and grouping visible bits by earliest hidden neighbor each reach 16. Neither constructed case finishes under any of the four. Order alone did not improve coverage.

In scope.log the peak tuple records the largest reachable size of one completed elimination result with domain size, hidden domain size and eliminated ID. The delta tuple gives the largest *allocation* during one completed step followed by the corresponding result statistics. On double the graded order exhausted 40000 cumulative creations at step 981 of 1969 after a peak result of 3084 nodes on 46 visible bits, which took 7361 creations in that step. Three other orders stopped one step earlier, on bit 1898. This says little about the most expensive remaining step or peak memory across factors.

Sol's separation is exact. Latent binary chain h_1 through h_n, with visible x,y and fee 4 Hamming(h,x) + Hamming(h,y) + adjacent transitions in h. Changing any mismatched h toward x saves four while costing at most three. Minimum is Hamming(x,y) plus transitions of x. Interleave x_i and y_i, remembering one preceding bit, for linear size. Order all x first and the residual differences F(x,e_i)−F(x,0) equal 1−2x_i. They recover x even modulo offsets, so this needs 2^n residuals. Both orders use the same hidden boundary of size 2n.

Tiny 400 cases and 4000 masks agree with dense on all orders. The previously unconfirmed (16,8) 5 aggregate matches on two orders. Four different partitions by one visible output also reassemble exactly. Eight branch checks match pinned minimum fees. This checks the implementation under varied decompositions, with shared logic in both symbolic aggregators. A fully independent aggregate remains open. Replay bash "$E/replay.sh" with E here. All scripts run directly, no second repeat of all four order sweeps. Next test a separate allocation sensitivity control and measure simultaneous live factors under a fixed memory envelope.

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

Evidence d2aa1b402b884c5120bc55b3a018019aed9637104b458b56d83f5c0797987dd3.
