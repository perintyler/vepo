# All occurrence marginals at one physical distance

Private bb959f2628803b4ea3576d14e16ea6e559599aa4ac9513f6b3da28fc5e85dbd4, status768 1c14bf19d0343655cb02868f51da14be49ae5264436f7b82c9eb741581d38d08. Direct runs preserved. Bash "$E/replay.sh" from Slot. Initial tiny script lacked imports for a separate legacy assertion. Corrected check769.py as in FIX.md.

Differentiate the coefficient of one distance with respect to a marker on each signed visible choice evaluated at one. Synthesis of [Darwiche's reverse propagation](https://arxiv.org/abs/1301.3847) and [algebraic model counting](https://arxiv.org/abs/1211.4475) on the projected, shift-normalized labelled circuit. A reverse entry at proof node p and relative degree j counts the number of compatible contexts per local assignment. Seed the target coefficient at the root. Process proof nodes from newest to oldest. At an addition send the context unchanged to both feasible children after adjusting the degree for shifts. At a product split the degree in all feasible ways and multiply by the other child's coefficient. At a literal add the product of inside and outside counts to that signed tally. The ordinary sum and product rules prove this on disjoint alternatives and independent domains. Equal scalar gates can have different signed provenance. Sol's x and its opposite have equal forward values but pooling both contexts at both labels doubles each tally. Each representative partitions total mass, and signs and constants expand back to occurrence IDs. Uniform counting over outputs has no workload interpretation.

All 848 distance classes from 400 exhaustive grids with 1,196 effects agree. Four larger minima and three modes completed. On double among 1,923 labels, 1,790 never change at minimum 53 and five must change. At mode 426, 913 never change and none must. Expected changed labels rise from 63.067 to 501.961. The first sweep uses 3,044 outside entries and 1,084 product degree trials, the second 592,576 and 2,135,234. For 16→0 case 5 the mode needs 1,264,212 entries and 5,433,324 trials. Greedy mode 409 stopped before inserting outside entry 2,000,001 after 10,612,510 trials. The limit counts cumulative entries even when freed. 

Compare updating only label-dependent ancestors for one pin. Double pins 0 and 1001 individually took 204,247 and 137,793 convolution pairs and two direct polynomial rebuilds confirmed all degrees. 16→0 pins 0 and 1052 took 167,593 and 207,614, likewise verified. Each matches both reverse tallies. A single recalculation can be cheaper. No extrapolation of four trials into measured savings across all labels. Next test whether these marginals yield an actual central software edit with minimum average disagreement and resolve the remaining mode.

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

Evidence 46054747007ccbdaffc33bcf3acfb72148e1e5367d12bf1f186f4e437d33f6b2.
