# Predict the dense split schedule before counting voters

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. ablate796 b699378dfdeb4b4a3e9aa28178c226ddd7fd51f95c7be32f6a822bba9d7d29e0. Replay from Slot via bash "$E/replay.sh". Fixed degree queries from panel795 in queries.json. No mode discovery in the forecast.

For a nonnegative [arithmetic circuit](https://arxiv.org/abs/1301.3847), forward Boolean supports are exact by union and Minkowski sum. At a sum, shift the parent demand back and intersect each child support. At a product for child X, take all nonnegative differences of demanded parent degrees and supported sibling degrees, intersect with X. Union incoming requests before processing any node. This is exact since all nonzero terms have positive multiplicity. Interval runs compute these sets by bit shifts and dilation. For vector lengths m,n the number of dense index pairs summing to at most t is T(t)−T(t−m)−T(t−n)+T(t−m−n), with T(t)=(t+1)(t+2)/2 on nonnegative integers and zero otherwise. Subtract prefix values at run endpoints. Sol's supports {0,10} show why counting useful pairs gives two at d=10 while the scanner charges eleven. Prediction depends on precise scanner semantics. Signed cancellation breaks Boolean support.

402 tiny grids, 852 classes across three policies. All 78 real case-policy predictions matched measured arithmetic pairs, reverse split trials, requested states and coefficient slots exactly. No large coefficients computed in this predictor. Reused one discovered proof per case. It is a cost model for these operations, independent of timings.

| choice | combined pairs and splits | reverse states | coefficient slots |
|---|---:|---:|---:|
| smallest extracted |24249008|1848035|1927925|
| minimize combined |21839263|2303536|2610061|
| also cap both storage counts at first policy |24249000|1848033|1927925|

The unconstrained rule picks smallest extracted nine times, plain eleven, largest six. Under both count ceilings only eight trial positions saved in aggregate. The three forecasts cost 398768 run visits and 263791 node visits plus plan preparation including 4703198 factor positions and 513937 heap join units. Automatically choosing among the three has little appeal for a single resource-limited query. Next characterize the optimum over *all* binary product trees analytically instead of instantiating schedules.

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

Evidence 04f84c111db2dda95a61e269585623ba3b9d84e14a565efafa37821db8394293.
