# One efficient archive for all sets of prepaid files

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960, move703 dde1d2e21f406bb9887e0f26a5307ee4f1ecd02e020b5eda9ef19dcee819c00e. On all 24 sampled source problems every possible set of prepaid files can be handled by an archive of one to four efficient visible repairs. Prepayment waives the path fee only. It changes neither feasibility nor byte prices. In particular on 8→0 sample 5 the prepayment on switch 407 recovers the reversal in move703.

## A favorable scenario per answer

For repair A let p count ordinary files, T be its set of optional files, b labelled bytes and f mismatches. At discount X its price is (p+|T minus X|,b,f). A is efficient somewhere iff it is efficient at X=T. Indeed the first price difference of A minus any competitor is minimized at T. Every file unique to A is free and every file unique to the other side costs one. Other differences are fixed. A strict dominator at T thus dominates everywhere. Retain equal triples on different XORs even if the competitor wins strictly elsewhere. This adapts the scenario principle in [interval combinatorial optimization](https://www.numdam.org/article/RO_2011__45_2_101_0.pdf) and [weak element analysis](https://www.sciencedirect.com/science/article/pii/S0167637701000785) to all Pareto-optimal XORs in a [decision diagram](https://arxiv.org/abs/1802.08637). No claim of absolute novelty.

Inside a product, optional union with another child's footprint simply adds that footprint to the local discount. Ordinary fees must add. Sol's counterexample is choosing c instead of a,b locally when a sibling already uses a,b. We keep one physical flag per ordinary file, so it can occur in only one independent component. Optional files instead become bits on the byte indicators. Merging equal prices combines alternatives after each product and assignment. Removing unreachable switches can always be realized by clearing all such switches, preserving satisfaction and weakly reducing every price. At an optimum this cannot clear any positive byte indicator. Thus a witness per efficient XOR survives even with zero path charges. Combining two independently efficient subresults alone would be insufficient without the final dominance filter.

## Checks

Lift_front.py e85607b6450096396fbe5d71851cd9261283c63dac06ee9e5e587bcf2c86961f adapted in compile704. For optional sets of 48–135 files the all-file archive summed 38 records over 24 anchors. It charged 569 states, 637048 scan visits, 5612 Pareto and 674 query comparisons including checks at every record's favorable scenario. Six direct lower703 solves per sample took 3414 states, 4861140 scans and 15156 Pareto charges. All 144 queries agreed, as did 144 more with correction files optional alone. Cases include repeats. These comparisons exclude source extraction, move discovery, and reuse by a stronger incremental solver. They do not establish timing gains. Many files may have no influence.

For the independent corrections, compare an archive dropping paid terms and waiving reserved physical scope charges with the full anchor archive at identical optional file identities. Every record had a full witness allowing all old toggles with fixed final endpoint. For each subset filter the archive with its prepaid files, add back the size of their union, their bytes and toggle count. This lower bound is attained for every record, preserving all ties as in move703. All 20 candidate groups certified and 80 direct probes matched, including both (14,9242,32) and (15,8992,31) for 105 and 407 together.

230 tiny anchors and 1776 exhaustive discount comparisons agreed. Equal-fee two-way choice has 2,1,1,2 ties over its four discounts. On n independent disjunctions with distinct optional paths and unequal fees each choice can win by waiving its own files. The archive grows to 2^n even though the undiscounted optimum is unique. At n=10 compilation retained 1024 records and expansion stopped at the tie guard. Replay bash "$E/replay.sh" from the Slot with E here. Next compare to numeric re-evaluation of a shared search DAG and measure actual discount influence.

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

Evidence d5a7c65bcad8b20ca664fb70fb353fa4cd375b23118eb2135ba756d76c19b85c.
