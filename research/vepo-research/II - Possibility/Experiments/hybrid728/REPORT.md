# Switching from buckets to factored residual sums

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, sweep727 da866957f1b79657d6317e7d63d48f75decf66999142ac1d7d385e23ab6ebe13. Failure on double and greedy at both 224 and 320 visible suffixes. In double after contracting to 224 variables, 69159 nodes had been allocated and 15731 nonterminal nodes remained in suffix factors. Residual conditioning exhausted 2M key cells after 26077 sum states. 17 historical completions under the 160000 sensitivity cap, all as in residency725. Six earlier hidden failures carried forward and (16,0) 7 failed at visible conditioning. The hybrid switching point did not solve growth in simultaneous residual support.

This combines [project-join](https://arxiv.org/abs/2008.08748) buckets with recursive summation over the same [compiled representation](https://arxiv.org/abs/1106.1819). Factor occurrences carry disjoint ownership of previously eliminated visible variables as Sol emphasized. Initially ownership is empty. Multiplying the whole bucket and eliminating one variable replaces the consumed factors by one occurrence owning their union plus that variable. Conditional on the future inputs those choices are Cartesian. Two equal diagrams can therefore share a computation but their occurrences still multiply. Recursive components use disjoint future variables as well. A terminal reached by conditioning contributes all four statistics, a nonterminal offset shifts fees only, and disappeared free visible bits contribute both branches.

Checked every possible transition depth on 400 tiny cases, 1173 complete effects and 4000 signed masks against dense and exhaustive results. All scripts ran directly. Replay bash "$E/replay.sh" here. Next normalize the whole moment tuple multiplicatively. Residuals differing by independent factors may then share one diagram even when their counts or totals differ.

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

Evidence 2d50c108a9c2eb06f8ccbbdfc02c74c067da256a74b2463798fbb59ee716b7af.
