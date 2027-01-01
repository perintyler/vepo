# Synthesizing a representative repair inside a prescribed distance class

Private bb959f2628803b4ea3576d14e16ea6e559599aa4ac9513f6b3da28fc5e85dbd4. gradient769 43914deb37d639c02d6067a3c7b700518513b1927e73e2a5f4d4bb65bae19bee. Direct runs preserved, bash "$E/replay.sh" from Slot. Greedy uses delay eight for both phases. This recovers its missing mode marginals with 1,793,404 reverse entries and 8,822,573 product degree trials. Other marginals come from frozen gradient769.

## Decision

At distance d give every distinct visible output equal weight. Among them choose one minimizing the sum of Hamming distances to the entire class. This adapts [distance-based judgment aggregation](https://arxiv.org/abs/1401.5863) to an implicitly represented population via [reverse differentiation](https://arxiv.org/abs/1301.3847). For N sets and k_i containing label i, omitting i contributes k_i and including it contributes N−k_i. The sum of coordinatewise minima is a lower bound. Deviating from each strict majority costs |N−2k_i|. Accumulate these costs by signed representative. Sol's three singletons score 4 each against a lower bound of 3.

Mark required relative degrees top down. A sum sends shifted degree sets to both children intersected with support. A product sends all differences with feasible sibling degrees. Then evaluate bottom up. Label decisions add their penalty, sums minimize over alternatives and products minimize over degree splits. Count tied optima by disjoint union and Cartesian product. Store one attaining arc or split, deleting solved prices after the last active parent, then recover an attaining visible vector. The deterministic decomposable provenance ensures no duplicates. Exhaustive checks covered 848 classes over 400 grids and 1,196 outputs including all tie counts. Eight selected vectors passed inverse lookup and independent pinned physical optimization.

## Mean label disagreements

| Input | Distance | Unconstrained bound | Best feasible | Middle rank |
|---|---:|---:|---:|---:|
| double | 53 |54|54.533|56.400|
| double |426|426.930|427.194|458.862|
| greedy |50|53.667|54|57.067|
| greedy |409|417.641|418.068|445.947|
| 8→0 case 0 |2|1|1.943|1.943|
| 8→0 case 0 |179|183.522|183.799|189.884|
| 16→0 case 5 |13|5.667|6.617|6.950|
| 16→0 case 5 |359|402.503|402.893|424.237|

All eight have infeasible strict majority requirements even allowing arbitrary tied bits. Seven strict improvements over the address baseline. At 8→0 distance two all 35 outputs tie. For double at 426, 592,576 active subproblems and 2,135,234 split trials after compiling the circuit and computing the marginals. The selected output changes 530 labels and 296,522 labelled bytes across 94 paths. Exact loss sums, ranks and tie counts in scope.log. Uniformity is an explicit design objective, with no usage inference. A central output may be expensive in bytes. Next determine the minimum byte bill preserving optimal consensus and the disagreement price of choosing by bytes first.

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

Evidence 80017c48e946ade4f1be2a98fc81c853eb6c3f37623621971c45b50c80e87b92.
