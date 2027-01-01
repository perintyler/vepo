# How many discounts actually matter?

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. Same 24 samples as rebate704 d5a7c65bcad8b20ca664fb70fb353fa4cd375b23118eb2135ba756d76c19b85c. For each input ask which file prepayments change the set of winning visible XORs. The exact minimum fixed support sizes are zero in 16 samples, one in five, two in two, three in one. The larger set needed to return the price with every XOR ranges up to 52. Counting all 2^135 discounts as useful work avoided would be misleading.

## Proof and baseline

Only paths occurring in some archive records and absent from others can alter comparisons. Enumerate these differing coordinates, and retain a coordinate iff an adjacent pair of masks changes the result. Each pair witnesses necessity and sequential flipping proves sufficiency. To return prices every live coordinate is necessary. Choose an efficient record containing it and prepay its files. Removing its own discount raises the path price or drops the record. The same XOR has the same path set in all its realizations.

Compile the paired solver into a DAG with explicit path flags. For each node store the union and intersection of charged paths over its derivations, combining independent products and alternatives. Each ordinary flag appears at most once per derivation. By induction memoize numeric Pareto values only on the difference, then add back the common charge. This is [component caching](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf) with a parameter projection and [multiobjective evaluation](https://arxiv.org/abs/1802.08637). Byte flags encode actual changed IDs on all winning derivations. The archive gets the same common-charge optimization. Sol requested exact ties and a cold build plus identical workloads.

## Results

All 3072 comparisons agreed. 64 random path masks per sample, then 64 one-bit updates with warm caches. The DAG and archive each visited 569 states once with 810190 and 637048 scans. The archive has an additional 555593 witness audit charge. During the random portion the DAG used 62625 probes, 36720 memo entries and 115320 nontrivial Pareto comparison slots. The archive used 1536 probes, 45 entries and 264 slots plus 4951 build slots. A slot counts the square of a price group count greater than one at a filter, irrespective of short circuit. The two dominance predicates have different costs. Updates added 1990 slots versus zero.

Archive totals were lower on eight samples, equal on twelve and higher on four. Five 8→0 cases account for 114220 of the DAG's 115320 random slots. Removing them leaves 1100 versus 1450 including archive build. Cases repeat. This is a concentrated win against a specified baseline. It does not establish broad speedup. 1556 tiny mask checks with exhaustive witnesses included 16 ties and 388 infeasible queries. On ten disjoint binary choices the numeric DAG has 32 nodes and uses 296 comparison slots over ten selective discounts while archive expansion hits the guard. Replay bash "$E/replay.sh" from the Slot with E here. Next remove fixed byte weights to test robustness against genuinely high-dimensional source priorities.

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

Evidence 032fca9cf4367993a77d2ed3b586cba3c72b28e7153b257aec147e21f28a4c1b.
